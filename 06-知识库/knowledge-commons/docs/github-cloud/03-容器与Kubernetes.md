# 03 · 容器与 Kubernetes：从 runc 到 GitOps 的完整链路

> 容器到底是怎么起来的？Kubernetes 凭什么能把坏掉的 Pod 补回来？GitOps 又凭什么说"集群状态就该等于 Git 里的 YAML"？这一篇用 32 个仍在维护的真实仓库把这三问串成一条链路：OCI 运行时规范 → CRI → 编排内核 → CNI 与网关 → 打包发布 → 策略与运行时安全。给两类人看：正在备赛世赛容器云模块、需要对着评分脚本逐条自测的同学（配合 [云计算知识体系 · 06 容器与编排](../knowledge/06-容器与编排.md) 与 [云计算实战训练包 · 说明书](../cloudlab/README.md) 的 L3/L4 关卡），以及想把"会用命令"升级成"知道命令背后发生了什么"的工程师。

---

## 学习目标

读完本篇，你应该能：

1. 画出 `runc → containerd → kubelet → kube-apiserver` 的调用链，并指出每一跳分别由哪份规范约束（OCI Runtime Spec / CRI / API）。
2. 用一份 Deployment + Service 的 YAML 在本地集群交付服务，并用探针与 `kubectl rollout status` 自证可用。
3. 面对 ImagePullBackOff、CrashLoopBackOff、Pod Pending 三类故障，在 10 分钟内定位到该看哪个组件的哪份信息。
4. 说清 Helm 与 Kustomize 的能力边界，并为 dev/staging/prod 三套环境各选其一完成交付。
5. 用 Argo CD 或 Flux 走完"提交 → 渲染 → 调和 → 健康判定"的发布闭环，并解释 sync wave 与自动回滚的触发条件。
6. 判断 Flannel、Calico、Cilium 三种 CNI 的实现差异与取舍，给出裸金属与云上集群各自的选择理由。
7. 在赛题语境下，把"这一步做砸了"翻译成"哪几个评分点会掉"。

---

## 正文

### 一、容器底座：runc、containerd 与 Moby 的分工

一条容器命令背后有两份规范把关：镜像的格式与布局由 OCI Image Spec 定义，容器的运行行为由 OCI Runtime Spec 定义。runc 是 Runtime Spec 的参考实现，它只做一件事——按 `config.json` 建好 namespace、挂好 cgroup、配好 seccomp，然后 `execve` 启动进程。containerd 是 Kubernetes 默认的 CRI 实现，负责拉镜像、拆层、做快照，再按 Runtime Spec 把 runc 拉起来。Moby 现在更像 Docker CLI 的服务端外壳，把镜像与容器的大部分能力下沉给了 containerd。

这条分工直接决定排障时该翻哪份日志：镜像拉不动，先查 containerd 的拉取日志与镜像仓库凭证；容器起来就退出，看 runc 报出的 namespace/cgroup 错误；CLI 行为本身不对，才去查 Moby。

| 组件 | 接口 / 规范 | 解决的问题 | 什么时候该翻它 |
|---|---|---|---|
| [opencontainers/runc](https://github.com/opencontainers/runc) | OCI Runtime Spec | namespace / cgroup / seccomp 隔离与进程启动 | 容器起不来，要确认"隔离"由谁做的 |
| [containerd/containerd](https://github.com/containerd/containerd) | CRI | 镜像拉取、分层、快照、容器生命周期 | ImagePullBackOff、快照与存储驱动问题 |
| [moby/moby](https://github.com/moby/moby) | Docker Engine API | CLI 到镜像、容器、网络的管理面 | 想知道 docker 命令背后哪一段在 containerd |
| [docker/compose](https://github.com/docker/compose) | compose.yaml | 一份 YAML 拉起多容器栈 | 本地复现生产拓扑、交付 compose 题面 |
| [docker/buildx](https://github.com/docker/buildx) | BuildKit | 多架构镜像构建与推送 | 题面要 arm64/amd64 双架构镜像推私有仓库 |

### 二、编排内核：Kubernetes 的三条主线

Kubernetes 的复杂度不在 API，而在三个循环：控制器的 reconcile 循环、调度器一次次的打分、kubelet 的 Pod 生命周期管理。带着三个问题去读源码，十万行代码就有了地图：一个 Deployment 变成 ReplicaSet、ReplicaSet 变成 Pod，是谁在盯着？Pod 为什么落到这台机器而不是那台？Pod 明明在节点上，状态却是 NotReady？

选型上也有现实差异：托管控制面（EKS/AKS）省掉 kube-apiserver 与 etcd 的运维，自建集群用 kubeadm 才有全部源码可读。赛题环境通常给的是现成集群，所以读源码的优先级是"调度打分"与"探针语义"，而不是 API Server 的鉴权实现。

### 三、网络平面：CNI、网关与服务网格

Kubernetes 自己只留了一条约定——Pod 是一台"机器"，每个 Pod 有独立 IP，剩下的全交给 CNI。三种主流实现的路线差别比想象中大：

| CNI | 实现路线 | 拿到什么 | 代价 |
|---|---|---|---|
| [flannel-io/flannel](https://github.com/flannel-io/flannel) | overlay（VXLAN / host-gw） | 十分钟起集群，几乎零学习成本 | 不提供网络策略，性能靠封装开销 |
| [projectcalico/calico](https://github.com/projectcalico/calico) | BGP + Felix 数据面 | NetworkPolicy、精细路由控制 | 组件多，BGP 概念有学习成本 |
| [cilium/cilium](https://github.com/cilium/cilium) | eBPF 数据面 | 高性能、L7 可见性、按身份授权 | 内核版本门槛高，调试栈更深 |

网络之上常被混在一起的是三件事：入口流量归 API 网关（[apache/apisix](https://github.com/apache/apisix) 这类云原生网关）；东西向治理与 mTLS 归服务网格（[istio/istio](https://github.com/istio/istio)、[linkerd/linkerd2](https://github.com/linkerd/linkerd2)）；K8s 之外的服务要拿到地址靠 MetalLB 或云厂商负载均衡（[metallb/metallb](https://github.com/metallb/metallb) 负责裸金属），域名则由 [kubernetes-sigs/external-dns](https://github.com/kubernetes-sigs/external-dns) 同步到云 DNS。想确认"这个 Pod 到底连了谁"，用 [cilium/hubble](https://github.com/cilium/hubble) 看流；kube-proxy 的 ipvs 链路查不通时，[cilium/pwru](https://github.com/cilium/pwru) 能在内核网络栈里定位包丢在哪一跳。

### 四、打包与发布：Helm、Kustomize 与 GitOps

模板还是补丁，这是 Helm 与 Kustomize 的分水岭。Helm 用 Go template 渲染 Chart，能写条件分支与多环境 values；Kustomize 不改 YAML，靠 overlay 打补丁，`kubectl` 内置、不必额外安装。经验值是：同一份工作负载要在多环境复用、差异只是镜像地址、副本数、资源配额时，Kustomize 更省心；差异涉及条件逻辑、还要打包分发给别人时，Helm 更合适。

发布这一段是赛题区分度最高的地方。GitOps 的内核是"声明式 + 单一事实源 + 持续调和"：[argoproj/argo-cd](https://github.com/argoproj/argo-cd) 用 Application 资源描述"哪个仓库、哪个路径、哪个集群"，由控制器持续比对期望状态与实际状态；[fluxcd/flux2](https://github.com/fluxcd/flux2) 是同一理念的另一套实现（CNCF 毕业）。灰度与回滚交给 [argoproj/argo-rollouts](https://github.com/argoproj/argo-rollouts)，按指标判定成败、不达标自动回滚；多步编排与批处理交给 [argoproj/argo-workflows](https://github.com/argoproj/argo-workflows)，每个 step 就是一个 Pod。

### 五、安全与策略：准入、证书与运行时行为

云原生的安全有三道闸，恰好对应三个仓库。准入是第一道：Kubernetes 的 Admission 阶段可以调用外部策略引擎，[open-policy-agent/opa](https://github.com/open-policy-agent/opa) 用 Rego 语言写通用策略，[kyverno/kyverno](https://github.com/kyverno/kyverno) 把策略写成 YAML 风格的 Kyverno Policy，更贴 K8s 使用习惯。证书是第二道：HTTPS 证书的签发与续期交给 [cert-manager/cert-manager](https://github.com/cert-manager/cert-manager)，避免"证书过期"这种低级失分。运行时行为是第三道：容器起来之后做了什么，只有内核视角看得清，[cilium/tetragon](https://github.com/cilium/tetragon) 用 eBPF 记录文件访问、进程 exec 与网络行为；想自己动手写 eBPF 程序，[cilium/ebpf](https://github.com/cilium/ebpf) 是纯 Go 库，门槛比 C 栈低不少。

### 六、本地实验场、运维台与全量速查

练习环境决定反馈速度。[kubernetes/minikube](https://github.com/kubernetes/minikube) 单机起一个集群，`minikube start --memory=3072` 就能用；[kubernetes-sigs/kind](https://github.com/kubernetes-sigs/kind) 把节点跑成容器，CI 里最省事；[k3d-io/k3d](https://github.com/k3d-io/k3d) 用 k3s 在 Docker 里拼多节点集群，比 minikube 轻得多（旧的 rancher/k3d 路径仍会重定向）。集群多了以后，用 [derailed/k9s](https://github.com/derailed/k9s) 这种终端管理台替代一长串 kubectl，能把"看状态"压缩到几秒；要把集群本身当资源管，用 [kubernetes-sigs/cluster-api](https://github.com/kubernetes-sigs/cluster-api) 声明式创建与伸缩集群。

下表是本篇涉及的全部仓库，星数、许可证与最近推送日期取自 GitHub API 实测值，未做任何估算。

| 仓库 | 星数 | 许可证 | 最近推送 | 一句话定位 | 什么时候该翻它 |
|---|---|---|---|---|---|
| [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) | 128817（12.9万★） | Apache-2.0 | 2026-11-01 | 生产级容器编排器本体 | 想搞懂控制器循环、调度打分、kubelet 三条主线时 |
| [moby/moby](https://github.com/moby/moby) | 72231（7.2万★） | Apache-2.0 | 2026-10-30 | Docker Engine 的服务端实现 | 想知道 docker CLI 与镜像/容器生命周期之间发生了什么 |
| [docker/compose](https://github.com/docker/compose) | 38568（3.9万★） | Apache-2.0 | 2026-10-30 | 用一份 YAML 定义并运行多容器应用 | 本地复现生产拓扑、写 compose 类交付物时 |
| [istio/istio](https://github.com/istio/istio) | 38481（3.8万★） | Apache-2.0 | 2026-11-01 | 服务网格：流量治理、mTLS、可观测一体 | 题面要求东西向加密、灰度与流量治理时 |
| [derailed/k9s](https://github.com/derailed/k9s) | 34905（3.5万★） | Apache-2.0 | 2026-10-31 | 终端里的 K8s 管理台 | 值班排障要在几秒内看清整个集群状态时 |
| [kubernetes/minikube](https://github.com/kubernetes/minikube) | 32218（3.2万★） | Apache-2.0 | 2026-10-31 | 本地单节点 Kubernetes | 练 L4 题面，或需要一条命令起集群时 |
| [helm/helm](https://github.com/helm/helm) | 30386（3.0万★） | Apache-2.0 | 2026-11-01 | K8s 包管理器，Chart 模板化 | 题面要求 helm install / upgrade / rollback 时 |
| [cilium/cilium](https://github.com/cilium/cilium) | 25752（2.6万★） | Apache-2.0 | 2026-11-01 | eBPF 驱动的 K8s 网络与安全 | 要读 CNI 插件源码、理解 eBPF 数据面时 |
| [argoproj/argo-cd](https://github.com/argoproj/argo-cd) | 24509（2.5万★） | Apache-2.0 | 2026-11-02 | 声明式持续部署，GitOps 事实标准 | 赛题 GitOps 全流程、ArgoCD 应用编排时 |
| [containerd/containerd](https://github.com/containerd/containerd) | 21452（2.1万★） | Apache-2.0 | 2026-11-01 | K8s 默认 CRI，镜像拉取与快照 | 排查 ImagePull、快照与存储驱动问题时 |
| [apache/apisix](https://github.com/apache/apisix) | 17283（1.7万★） | Apache-2.0 | 2026-10-30 | 云原生 API 网关 | 入口层的限流、鉴权、灰度路由类题面 |
| [argoproj/argo-workflows](https://github.com/argoproj/argo-workflows) | 17077（1.7万★） | Apache-2.0 | 2026-10-30 | K8s 上的工作流引擎 | 批处理与多步编排类任务 |
| [kubernetes-sigs/kind](https://github.com/kubernetes-sigs/kind) | 15587（1.6万★） | Apache-2.0 | 2026-10-29 | 用 Docker 跑本地 K8s，测试集群首选 | CI 里要一条命令建多节点集群时 |
| [cert-manager/cert-manager](https://github.com/cert-manager/cert-manager) | 14146（1.4万★） | Apache-2.0 | 2026-11-01 | 自动签发与续期 K8s TLS 证书 | HTTPS 与证书链类评分点 |
| [opencontainers/runc](https://github.com/opencontainers/runc) | 13521（1.4万★） | Apache-2.0 | 2026-11-01 | OCI Runtime Spec 参考实现 | 想看清容器到底是怎么被创建出来的 |
| [open-policy-agent/opa](https://github.com/open-policy-agent/opa) | 12419（1.2万★） | Apache-2.0 | 2026-11-01 | 通用策略引擎与 Rego 语言 | 要在准入或网关层统一一套策略时 |
| [kubernetes-sigs/kustomize](https://github.com/kubernetes-sigs/kustomize) | 12191（1.2万★） | Apache-2.0 | 2026-11-01 | 无模板的声明式配置管理，kubectl 内置 | 多环境 overlay（dev/staging/prod）交付时 |
| [linkerd/linkerd2](https://github.com/linkerd/linkerd2) | 11524（1.2万★） | Apache-2.0 | 2026-10-30 | 轻量级、安全优先的服务网格 | Istio 太重时做 mTLS 与流量治理的替代方案 |
| [flannel-io/flannel](https://github.com/flannel-io/flannel) | 9564（9.6k★） | Apache-2.0 | 2026-10-30 | 最简单的 K8s 容器网络实现 | 理解 overlay 原理，或搭最省事的集群时 |
| [kubernetes-sigs/external-dns](https://github.com/kubernetes-sigs/external-dns) | 9145（9.1k★） | Apache-2.0 | 2026-11-02 | 把 K8s Service 动态同步到云 DNS | 打通域名解析与证书签发链路时 |
| [fluxcd/flux2](https://github.com/fluxcd/flux2) | 8490（8.5k★） | Apache-2.0 | 2026-11-01 | CNCF 毕业的 GitOps 方案 | 题面指定 Flux，或要做多集群 GitOps 时 |
| [metallb/metallb](https://github.com/metallb/metallb) | 8392（8.4k★） | Apache-2.0 | 2026-10-29 | 裸金属 K8s 的 L2/L3 负载均衡实现 | 私有云/裸金属要给 Service 外部地址时 |
| [kyverno/kyverno](https://github.com/kyverno/kyverno) | 8307（8.3k★） | Apache-2.0 | 2026-11-01 | K8s 原生的策略即代码 | 准入控制、镜像加固、策略豁免类评分点 |
| [cilium/ebpf](https://github.com/cilium/ebpf) | 8027（8.0k★） | MIT | 2026-11-01 | 纯 Go 的 eBPF 库 | 想用 Go 读写、修改并加载 eBPF 程序时 |
| [projectcalico/calico](https://github.com/projectcalico/calico) | 7410（7.4k★） | Apache-2.0 | 2026-10-31 | 云原生网络与网络安全 | 需要 NetworkPolicy 与更可控的路由时 |
| [k3d-io/k3d](https://github.com/k3d-io/k3d) | 6605（6.6k★） | MIT | 2026-10-26 | 在 Docker 里跑 k3s 多节点集群 | 要轻量多节点、模拟节点故障时 |
| [cilium/tetragon](https://github.com/cilium/tetragon) | 5140（5.1k★） | Apache-2.0 | 2026-11-01 | eBPF 运行时安全与行为观测 | 题面要求运行时检测、文件访问审计时 |
| [docker/buildx](https://github.com/docker/buildx) | 4539（4.5k★） | Apache-2.0 | 2026-10-29 | BuildKit 驱动的多架构镜像构建 | 构建 arm64/amd64 双架构镜像并推私有仓库时 |
| [cilium/hubble](https://github.com/cilium/hubble) | 4373（4.4k★） | Apache-2.0 | 2026-10-30 | 基于 eBPF 的网络、服务与安全流观测 | 排查"到底谁访问了谁"时 |
| [kubernetes-sigs/cluster-api](https://github.com/kubernetes-sigs/cluster-api) | 4345（4.3k★） | Apache-2.0 | 2026-10-30 | 用 K8s 声明式管理 K8s 集群 | 多集群生命周期、机器池自动伸缩类题面 |
| [cilium/pwru](https://github.com/cilium/pwru) | 3846（3.8k★） | Apache-2.0 | 2026-10-30 | eBPF 内核网络调试器 | kube-proxy/ipvs 链路不通、要抓包定位时 |
| [argoproj/argo-rollouts](https://github.com/argoproj/argo-rollouts) | 3616（3.6k★） | Apache-2.0 | 2026-11-02 | 金丝雀与蓝绿渐进式发布 | 题面要求按指标自动回滚的灰度发布 |

#### 精读 1：opencontainers/runc —— 看清容器是怎么被创建出来的

带着一个问题读：namespace 与 cgroup 分别由哪几行代码建立？目录看 `libcontainer/`：`config.go` 把 OCI 的 `config.json` 翻译成内部配置，`container_linux.go` 负责 Linux 侧资源限制（cgroup 路径、namespace 组合），`standard_init_linux.go` 是容器内 init 进程真正动手的地方——挂载 rootfs、切换 root 与 uid、收尾时 exec 用户进程。读法：先跑一遍 `runc spec` 生成一份 config.json，再逐段对照代码，看每个字段在哪里被消费。

#### 精读 2：kubernetes/kubernetes —— 按三条主线切，别通读目录

带着三个问题：Deployment → ReplicaSet → Pod 是谁在调和？调度器凭什么打分？探针失败谁来重启？对应三处代码：`pkg/controller/` 是各控制器的 reconcile 循环，`pkg/scheduler/framework/` 是打分插件（节点亲和、污点容忍、拓扑分布各一个插件），`pkg/kubelet/` 管节点侧（探针、Pod 生命周期、cgroup 回收）。配套读 `staging/src/k8s.io/api/core/v1/types.go`，那是所有对象模型的源头定义。

#### 精读 3：argoproj/argo-cd —— 搞懂"调和"这两个字

带着一个问题：Git 里的 YAML 与集群实际状态不一致时，控制器做了什么？路径：`controller/` 里的 Application controller 取期望状态与实际状态，`reposerver/` 拉仓库并渲染 Helm/Kustomize 模板后缓存结果，`server/application/` 暴露 gRPC 与 HTTP 接口。读完你会明白 self-heal、prune、sync wave 三个开关分别对应哪一类不一致。

#### 精读 4：cilium/cilium —— 理解数据面为什么快

带着一个问题：一次 Pod 到 Pod 的连接，eBPF 程序挂在哪几个 hook 上？路径：`bpf/` 是编译进内核的数据面代码，`pkg/datapath/` 是 Go 侧的装载与状态同步，`pkg/k8s/` 把集群对象翻译成 Cilium 内部模型。想验证的话，装完集群用 Hubble CLI 看流，就是这段逻辑的可观测出口。

```bash
# 起一个本地单节点集群（L4 关卡同款，先保证资源够）
minikube start --memory=3072 --driver=docker

# 观察调度与就绪状态
kubectl get pods -o wide
kubectl describe pod -l app=web | head -40

# 排障三件套：事件、日志、发布状态
kubectl get events --sort-by=.lastTimestamp | tail -20
kubectl logs -l app=web --tail=50
kubectl rollout status deployment/web --timeout=60s
kubectl rollout undo deployment/web
```

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  labels:
    app: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: web
          image: nginx:1.27
          ports:
            - containerPort: 80
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              cpu: 500m
              memory: 256Mi
          readinessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 5
            periodSeconds: 10
```

```python
import hashlib
import json

manifest = {
    "schemaVersion": 2,
    "mediaType": "application/vnd.oci.image.manifest.v1+json",
    "layers": [{"mediaType": "application/vnd.oci.image.layer.v1.tar+gzip", "size": 1024}],
}
raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
print("manifest digest:", hashlib.sha256(raw).hexdigest()[:16])
print("layer count:", len(manifest["layers"]))
```

---

## 动手清单

1. [ ] 装好 Docker 后跑通 `docker run --rm hello-world`，再用 `docker inspect` 找到该容器的 PID、namespace 与 cgroup 路径，产出：一页隔离机制笔记。
2. [ ] 用 minikube 起集群并部署：`minikube start --memory=3072`，`kubectl create deployment web --image=nginx:1.27`，`kubectl expose deployment web --port=80`，产出：`kubectl rollout status deployment/web` 成功日志。
3. [ ] 故意制造一次 ImagePullBackOff（用一个不存在的 tag），用 `kubectl describe pod` 与 `crictl pull` 定位，产出：排障记录（现象 → 证据 → 结论）。
4. [ ] 用 Helm 完成一次发布闭环：`helm repo add bitnami https://charts.bitnami.com/bitnami`，`helm install my-nginx bitnami/nginx --set replicaCount=2`，再 `helm upgrade` 改 values、`helm rollback` 回退，产出：release 的 revision 列表。
5. [ ] 用 Kustomize 做两套环境：同一份 base 加 dev/prod 两个 overlay，用 `kubectl kustomize overlays/prod` 输出并与 base 做 diff，产出：差异清单。
6. [ ] 跑一次 Argo CD 最小闭环：建一个指向自己 Git 仓库的 Application，改一次镜像 tag 验证集群自动跟随，产出：Sync 状态从 OutOfSync 变 Synced 的记录。
7. [ ] 用 `kubectl top pods` 观察一次 HPA 扩容前后，写下 200 字结论，说明扩容对请求耗时的影响。

---

## 自测

1. 集群里一个 Pod 卡在 ImagePullBackOff。按本篇的仓库分工，你的排查顺序是什么？每一步具体看哪个组件的什么信息？
2. Flannel、Calico、Cilium 三种 CNI 的实现路线各是什么？给一个"必须选 Cilium、不能选 Flannel"的场景。
3. 同样是"把配置发到集群"，Helm、Kustomize、Argo CD 各管哪一段？给一条三段都用上的链路，并说明 GitOps 场景下 Helm 模板在谁那一侧渲染。
4. `kubectl apply` 之后 Pod 一直 Pending，而节点资源明明够。至少给出三个可能原因，并说明各看哪个字段。
5. 赛题要求"用 GitOps 把应用发布到集群，发布失败要能自动回滚"。你会怎么组合仓库？为什么 Rollout 资源不能被 Argo CD 反复"纠正"回去？

<details>
<summary>参考答案</summary>

1. 排查顺序：① `kubectl describe pod` 看 Events 里的具体报错，区分凭证问题（401/403）、镜像不存在（manifest unknown）与网络超时；② 私有仓库场景检查 ServiceAccount 与 imagePullSecrets 是否存在、secret 里的 dockerconfigjson 是否匹配仓库地址（地址写错、缺协议头、大小写不匹配都会变成 ImagePullBackOff）；③ 确认镜像 tag 与节点架构，`docker buildx imagetools inspect` 看多架构清单里是否含本节点架构；④ 在运行时层复现，`crictl pull` 拉同一个镜像，看 containerd 日志；⑤ 若镜像由 CI 构建，检查 Dockerfile 与 buildx 产出的 digest 是否真的推到了目标仓库。对应仓库：[containerd/containerd](https://github.com/containerd/containerd)、[docker/buildx](https://github.com/docker/buildx)，多架构清单的结构则由 OCI Image Spec 定义。
2. Flannel 是 overlay 封装（VXLAN / host-gw），只保证连通性；Calico 走 BGP + Felix，能下发 NetworkPolicy 并控制路由；Cilium 用 eBPF 在内核 hook 上完成转发与策略。必须选 Cilium 的场景：需要 L7 可见性（按 HTTP 路径观测、限流）或用 Hubble 追调用链；高连接数场景要绕开 kube-proxy/ipvs 的瓶颈；需要按工作负载身份做零信任授权。此时 Flannel 不提供 NetworkPolicy，Cilium 才有；Calico 提供 NetworkPolicy，但没有 eBPF 数据面。
3. Helm 管"模板 + values 渲染成最终 YAML"并管理 release（可 upgrade / rollback）；Kustomize 管"在基础 YAML 上做环境 overlay 补丁"，无模板；Argo CD 管"持续调和 Git 与集群实际状态"，它是发布控制器而不是渲染器。完整链路：仓库里放 `chart/`（Helm 模板）→ Argo CD 的 Application 指向该仓库与 chart 路径 → repo-server 拉仓库并渲染 Helm 模板 → 生成结果与集群实际状态比对 → sync 生效。关键点：模板渲染发生在 Argo CD 一侧（repo-server），不是本地 `helm template` 后提交产物——这正是"单一事实源是 Git 里的源文件"的关键。
4. ① 调度约束不满足：`kubectl describe pod` 的 Events 里出现 "Insufficient cpu/memory"，看 requests/limits 与节点 allocatable 的对比；② 污点与容忍：节点有 taint 而 Pod 没有对应 toleration，Events 显示 "had taint ... that the pod didn't tolerate"；③ 节点选择器或 nodeSelector / 节点亲和指向不存在的标签，Events 显示 "node(s) didn't match Pod's node affinity"；④ PVC 未绑定（PVC 处于 Pending）导致 Pod 无法调度；⑤ 资源配额或拓扑分布约束。排查顺序固定：先 `kubectl describe pod` 看 Events（调度失败原因都写在这里），再看 `kubectl describe node` 的 taint 与 Allocatable。
5. 组合方式：[argoproj/argo-cd](https://github.com/argoproj/argo-cd) 做持续调和（Application + sync policy + self-heal），[argoproj/argo-rollouts](https://github.com/argoproj/argo-rollouts) 做金丝雀分析与自动 abort，[helm/helm](https://github.com/helm/helm) 提供多环境 values，[cert-manager/cert-manager](https://github.com/cert-manager/cert-manager) 随发布自动签发证书，指标源（Prometheus）供 Rollouts 判定。Rollout 资源不能被 Argo CD 反复纠正，是因为 Rollouts 会在 rollout 过程中改写 spec（副本数、流量权重、当前 step），而 Argo CD 的 self-heal 会把 spec 拉回 Git 里的初始版本，两者互搏会来回抖动；正确做法是把 Rollout 的可变部分交给控制器管理，Git 里只保留稳定的模板与参数（用 syncOptions 忽略相关差异或让 Argo CD 只管镜像与配置变更）。

</details>

---

## 延伸资源

- [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) —— 编排器本体，读它的控制器与调度框架才算入门
- [opencontainers/runc](https://github.com/opencontainers/runc) —— 容器"是怎么被创建出来"的唯一权威答案
- [containerd/containerd](https://github.com/containerd/containerd) —— K8s 默认 CRI，镜像与容器的真实落地点
- [cilium/cilium](https://github.com/cilium/cilium) —— eBPF 数据面，云原生网络深水区
- [argoproj/argo-cd](https://github.com/argoproj/argo-cd) —— GitOps 事实标准，赛题与生产都在用
- [helm/helm](https://github.com/helm/helm) —— Chart 模板语法是 K8s 交付的必修课
- [kubernetes-sigs/kustomize](https://github.com/kubernetes-sigs/kustomize) —— 无模板声明式配置，kubectl 内置
- [apache/apisix](https://github.com/apache/apisix) —— 云原生 API 网关，入口层的成熟答案
- [云计算知识体系 · 06 容器与编排](../knowledge/06-容器与编排.md) —— 本篇的上游知识地图：对象模型、Helm、GitOps 的完整清单
- [云计算实战训练包 · 说明书](../cloudlab/README.md) —— L3 容器化、L4 Kubernetes 两关的题面与自动评分脚本
