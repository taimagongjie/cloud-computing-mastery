# 06 · 可观测性与 SRE：从"机器还活着"到"用户体验没变差"

> 这一篇解决三个具体问题：线上出问题时你怎么在 5 分钟内知道、知道之后该做什么、以及怎么在它坏之前就知道。可观测性不是"装一堆监控"，而是用外部可验证的信号去复现系统内部状态——这句定义的前半段在 [云计算知识体系 · 08 可观测性与性能工程](../knowledge/08-可观测性与性能工程.md) 已经讲过，本篇接着往下走：把指标、日志、追踪、剖析四类信号落到 25 个具体的开源仓库上，再把 SLO、错误预算、告警治理写成可以照着做的动作，最后接到 [云计算知识体系 · 11 竞赛实战指南](../knowledge/11-竞赛实战指南.md) 的赛项评分点上。术语第一次见到中英两版时，建议顺手在 [中英术语对照](../glossary/01-中英术语对照.md) 里查一遍。

---

## 学习目标

读完本篇，你应该能：

1. 说清 metrics / logs / traces / profiles 各自回答什么问题、成本量级差多少，并给同一个故障选出正确的信号组合，而不是"全开"。
2. 把一句业务要求翻译成一个可计算的 SLI（分子、分母、窗口、排除项都写清楚），并算出 28 天窗口下允许坏多久。
3. 用 burn rate（燃尽率）判断"现在该不该叫人"，并解释多窗口多燃尽率告警为什么既能快速发现、又不会误报。
4. 说清 Alertmanager 的分组、路由、抑制、静默四个机制分别解决什么问题，并为集群写出一份可执行的路由配置。
5. 在 25 个可观测性仓库里按"采集 → 存储 → 查询 → 告警 → 剖析"定位自己该用哪几个，不被 star 数和营销话术带偏。
6. 用 bpftrace 或 BCC 在不重启服务、不改代码的前提下定位一次 IO 或网络问题，并解释它凭什么能看到内核里的事。
7. 给一个服务写出一页 runbook，让一个没参与开发的人在半夜照着做就能止损。
8. 判断一次故障属于"业务问题"还是"监控问题"，并给出可验收的整改项。

---

## 正文

### 一、从"还活着"到"没变差"：四种信号，四种价差

进程在、端口在、ping 得通，这是"机器还活着"。但用户在意的是"下单还能不能成功""页面是不是变慢了"。这两者之间的距离，就是可观测性要填的坑。

先认清信号。四类信号回答四类问题：metrics（指标）是一个数字或一条时间序列，最便宜，回答"现在有多糟"；logs（日志）是带上下文的文本行，回答"到底发生了什么"；traces（追踪）是一次请求在各服务间的完整路径，回答"慢在哪一跳、错在哪一层"；profiles（剖析）是采样得到的火焰图，回答"哪段代码吃掉了 CPU"。成本差距是数量级的：一个 counter 指标和"每 5 秒采一次全栈火焰图"不是同一笔钱。

Google SRE 提炼过四个黄金信号：延迟、流量、错误、饱和度。前三个用户能直接感知，第四个不能——饱和度（CPU、内存、连接池、队列长度）恰恰是先行指标，它通常在延迟崩掉之前先动。

信号之外还有视角。黑盒是从外部探测服务是否可用，白盒是服务自己暴露内部指标。Uptime Kuma 属于黑盒，Prometheus 属于白盒，两者都要留着：外部探测失败而内部指标正常，多半是 DNS、证书或负载均衡这一层的问题，而不是应用本身。

### 二、工具全景：25 个仓库分别站在哪一环

这一环最容易踩的坑，是按 star 数挑工具。可观测性栈是一条链：采集（把数据从机器上取出来）→ 存储（时序、日志、追踪）→ 查询与展示 → 告警 → 事后剖析。每一环都有多个选择，而且选择会互相传染：选 Loki 还是 Elasticsearch，决定了日志字段该怎么设计；选不选 OpenTelemetry，决定了你以后换后端要改多少代码。

下面这张表按 star 数排序，把 25 个仓库各自的位置、许可证和活跃度摊开看。**许可证一栏请当成"待确认"读**：标"见仓库"的几个（Elasticsearch、detection-rules、libbpf、awesome-prometheus-alerts）没有可被 SPDX 直接识别的标准许可证，商业使用前必须自己去读仓库里的 LICENSE 文件；AGPL-3.0 的几个（Grafana、Loki、Tempo、Pyroscope、OpenObserve）如果是"改了源码还对外提供网络服务"，同样有开源义务；Apache-2.0 / MIT / MPL-2.0 最省心。

| 仓库 | 星数 | 许可证 | 最后推送 | 一句话定位 | 什么时候该翻它 |
|---|---|---|---|---|---|
| [louislam/uptime-kuma](https://github.com/louislam/uptime-kuma) | 93155 | MIT | 2026-11-02 | 自托管可用性监控，带状态页与多通道通知 | 想从外部视角盯住入口和关键依赖，30 分钟内要一个能给人看的状态页 |
| [elastic/elasticsearch](https://github.com/elastic/elasticsearch) | 78454 | 见仓库 | 2026-11-01 | 分布式 RESTful 搜索引擎，日志分析的经典底座 | 需要全文检索、多字段聚合、长周期留存日志时 |
| [grafana/grafana](https://github.com/grafana/grafana) | 77624 | AGPL-3.0 | 2026-11-02 | 指标、日志、追踪的统一可视化与查询层 | 数据散在 Prometheus、Loki、Elasticsearch 里，需要一个统一入口和看板 |
| [prometheus/prometheus](https://github.com/prometheus/prometheus) | 66897 | Apache-2.0 | 2026-11-01 | 拉取式监控与时序数据库，PromQL 是事实标准 | 要给服务定 SLO、写告警规则、算错误预算时，一切指标计算的地基 |
| [grafana/loki](https://github.com/grafana/loki) | 29105 | AGPL-3.0 | 2026-11-02 | 只索引标签的日志系统，像 Prometheus 一样查日志 | 日志量大但结构稳定（服务名、环境、级别是标签），想要低成本留存 |
| [cilium/cilium](https://github.com/cilium/cilium) | 25752 | Apache-2.0 | 2026-11-01 | 基于 eBPF 的网络、安全与可观测 | 要在 K8s 里拿到 Pod 级网络流量与 DNS 可视化时（本系列 07 篇还会从安全角度用它） |
| [jaegertracing/jaeger](https://github.com/jaegertracing/jaeger) | 23366 | Apache-2.0 | 2026-11-02 | CNCF 分布式追踪平台，自带查 trace 的 UI | 微服务调用链排查，想快速看到"哪个 span 慢"又不打算自建存储时 |
| [vectordotdev/vector](https://github.com/vectordotdev/vector) | 22787 | MPL-2.0 | 2026-11-01 | 高性能可观测数据管道，source → transform → sink | 集群里 agent 已经有五六个，要收编成一条管道并改写字段时 |
| [iovisor/bcc](https://github.com/iovisor/bcc) | 22725 | Apache-2.0 | 2026-10-02 | BPF 工具集，IO、网络、进程分析脚本合集 | 想直接用现成脚本看"谁在读写文件、谁在连端口"时 |
| [openobserve/openobserve](https://github.com/openobserve/openobserve) | 22658 | AGPL-3.0 | 2026-11-02 | 单二进制交付的日志/指标/追踪平台 | 不想自己拼 Prometheus + Loki + Grafana，要一体化方案时 |
| [dastergon/awesome-sre](https://github.com/dastergon/awesome-sre) | 13748 | CC0-1.0 | 2025-08-28 | SRE 与生产工程资源总表（站点 sre.xyz） | 想系统补 SRE 知识、按主题找权威资料时 |
| [grafana/pyroscope](https://github.com/grafana/pyroscope) | 11711 | AGPL-3.0 | 2026-11-02 | 持续性能剖析平台，能定位到具体代码行 | 指标只告诉你"慢"，需要知道"哪一行代码慢"时 |
| [bpftrace/bpftrace](https://github.com/bpftrace/bpftrace) | 10400 | Apache-2.0 | 2026-11-01 | 面向 Linux 的高层 eBPF 追踪语言 | 想临时在生产机上量函数耗时、IO 字节数，又不想改代码时 |
| [prometheus/alertmanager](https://github.com/prometheus/alertmanager) | 8677 | Apache-2.0 | 2026-11-01 | 告警分组、路由、抑制与静默 | 告警太吵、值班被淹没时（这一环最容易被跳过，也最值钱） |
| [samber/awesome-prometheus-alerts](https://github.com/samber/awesome-prometheus-alerts) | 8232 | 见仓库 | 2026-10-30 | 现成的 Prometheus 告警规则集与生成器 | 不知道该写哪些告警、想先抄一份社区规则再裁剪时 |
| [open-telemetry/opentelemetry-collector](https://github.com/open-telemetry/opentelemetry-collector) | 7727 | Apache-2.0 | 2026-10-31 | 厂商中立的采集、处理、导出管道 | 想让指标日志追踪走同一条管道、不被单一厂商绑定时 |
| [grafana/tempo](https://github.com/grafana/tempo) | 5551 | AGPL-3.0 | 2026-11-01 | 高吞吐、依赖极少的分布式追踪后端 | 已有 Grafana 栈、要低成本大规模存 trace 时 |
| [open-telemetry/opentelemetry-specification](https://github.com/open-telemetry/opentelemetry-specification) | 4381 | Apache-2.0 | 2026-10-31 | OpenTelemetry 规范本体（信号语义与 SDK 要求） | 读任何 OTel 实现之前先读它，别拿实现反推语义 |
| [grafana/alloy](https://github.com/grafana/alloy) | 3660 | Apache-2.0 | 2026-10-30 | OTel Collector 发行版，管道可编程 | 想用一个 agent 取代 Prometheus Agent / Node Exporter / OTel Collector 多件套时 |
| [open-telemetry/opentelemetry-ebpf-profiler](https://github.com/open-telemetry/opentelemetry-ebpf-profiler) | 3224 | Apache-2.0 | 2026-10-30 | 无侵入生产级剖析器，覆盖 C/C++/Go/Java/Python 等 | 想不改一行代码就看到生产环境 CPU 热点时 |
| [elastic/detection-rules](https://github.com/elastic/detection-rules) | 2947 | 见仓库 | 2026-11-01 | Elastic 安全检测规则库，带 ATT&CK 威胁映射 | 做检测工程、要现成规则与覆盖度参考时 |
| [libbpf/libbpf](https://github.com/libbpf/libbpf) | 2778 | 见仓库 | 2026-11-01 | libbpf 上游镜像，eBPF 用户态加载库 | 自己写 eBPF 程序（C / Go / Rust）需要加载与重定位基础设施时 |
| [redbearder/The-Site-Reliability-Workbook-CHS](https://github.com/redbearder/The-Site-Reliability-Workbook-CHS) | 685 | Apache-2.0 | 2024-08-01 | 《站点可靠性工作手册》中文译本 | 团队只有中文环境、想读懂 SLO 与告警实践的原文时 |
| [google/slo-generator](https://github.com/google/slo-generator) | 564 | Apache-2.0 | 2026-08-12 | 计算 SLI、SLO、错误预算与燃尽率并导出报告 | 想把 SLO 计算从手算变成流水线里的一条命令时 |
| [michaelkkehoe/awesome-sre-cheatsheets](https://github.com/michaelkkehoe/awesome-sre-cheatsheets) | 201 | MIT | 2020-12-29 | SRE 应急速查表合集 | 值班时手边没网、需要一眼查到命令时 |

按角色重新切一遍，选型逻辑会更清楚：

| 你要解决的问题 | 该用哪几个（都在上表里） | 为什么是它们 | 坑在哪 |
|---|---|---|---|
| 入口还活着吗 | Uptime Kuma（黑盒）+ Prometheus（白盒） | 两个视角互为证伪，能区分"应用挂了"和"入口挂了" | 探测本身会被网络抖动误伤，要多地探测再比对 |
| 服务慢在哪一段 | Prometheus（RED 指标）→ Tempo 或 Jaeger（trace）→ Pyroscope 或 OTel eBPF Profiler（profile） | 指标圈定范围，trace 定位调用链，profile 定位代码行 | 三种存储成本差一个量级，先用指标圈范围，再开 trace |
| 日志怎么查 | Vector 或 Alloy 采集 → Loki；要全文检索和复杂聚合就换 Elasticsearch | Loki 索引标签、成本低；Elasticsearch 全文倒排、能力强 | Loki 的标签基数要压住，否则索引比正文还大 |
| 告警怎么才不吵 | Prometheus 规则 + Alertmanager + awesome-prometheus-alerts 起步 | 分组、抑制、静默三件套决定值班体验 | 路由写错会静默掉真告警，改路由必须评审 |
| 内核级排障 | bpftrace（临时手写）+ BCC（现成脚本）+ Cilium（常驻网络视角） | 不用重启进程就能看到内核里发生的事 | eBPF 探针有开销，Profile / Timer 类型比 kprobe 便宜得多 |
| 数据怎么汇成决策 | OTel Collector 或 Alloy 统一出口 + Grafana 看板 + slo-generator 算 SLO | 管道中立，换后端不动应用代码 | 字段语义要在 OTel 规范上对齐，别自创一套 |

### 三、SLO 与错误预算：把"靠谱"翻译成能算的数

SLO（Service Level Objective，服务水平目标）的难点从来不是"定多少"，而是"怎么算"。可执行的配方有四步。

**第一步，定义 SLI。** SLI（Service Level Indicator，服务水平指标）必须是分子分母都写死的比率。以"下单接口"为例：分子是业务校验通过的请求数（2xx 且订单落库成功），分母是所有到达后端、且不是客户端参数错误的请求数（剔除 4xx 里的业务参数错误），窗口取滚动 28 天，另外明确剔除计划内维护窗口和用户主动取消。把"剔除哪些"写进 SLI 定义里，比事后争论"这次算不算故障"省事得多。

**第二步，定目标并换算成时间。** 内部系统常用 99.9%，对外 API 从 99.95% 起步。目标一旦定下，允许出错的量就有了硬上限：

| SLO 目标 | 允许错误率 | 28 天内允许坏多久 | 怎么理解 |
|---|---|---|---|
| 99.00% | 1% | 403.2 分钟（约 6.7 小时） | 基本等于没有承诺 |
| 99.50% | 0.5% | 201.6 分钟（约 3.4 小时） | 每天都能坏十几分钟 |
| 99.90% | 0.1% | 40.3 分钟 | 内部系统的常见档 |
| 99.95% | 0.05% | 20.2 分钟 | 对外 API 的起点 |
| 99.99% | 0.01% | 4.0 分钟 | 一次故障只能撑四分钟 |

这段换算不必手算，让脚本算：

```python
# 把 SLO 目标换算成"允许坏多久"，选档时不用拍脑袋
WINDOW_MINUTES = 28 * 24 * 60

for slo in (0.99, 0.995, 0.999, 0.9995, 0.9999):
    allowed = WINDOW_MINUTES * (1 - slo)
    print(f"SLO {slo * 100:7.3f}%  允许错误率 {(1 - slo) * 100:6.3f}%  "
          f"28 天最多坏 {allowed:7.2f} 分钟")
```

**第三步，算燃尽率。** burn rate（燃尽率）= 实际错误率 ÷ 允许错误率。它表达的是"错误预算正以多快的速度被烧掉"。燃尽率等于 1 表示按当前速度恰好在窗口末尾用完预算；等于 14.4 表示一天半就用光 28 天的预算，必须立刻处理。

**第四步，用错误预算管发布节奏。** 预算充足就照常发版；预算吃紧就把新功能往后放，只修 P0；预算耗尽则冻结发布，人力全部投向稳定性。这不是形式主义——它把"要不要为了赶功能而牺牲稳定性"变成一个数字上的决策，而不是一次争吵。想省事可以直接用 [google/slo-generator](https://github.com/google/slo-generator) 把这套计算做成流水线里的一条命令。

### 四、告警治理：让每一条告警都值得被响应

告警泛滥的根因通常不是工具不行，而是没有人定义"什么情况值得半夜叫人"。《站点可靠性工作手册》给出的判据是**症状式告警**：对用户可见的症状告警（错误率、延迟、成功率），不要对原因告警（CPU 高、重启次数、磁盘 90%），除非你已经量化验证过这个原因和症状之间的相关性。CPU 80% 的告警在扩容期会天天响，它响的时候用户往往什么都没感觉到。

落到 Alertmanager 上，是四件事：

1. **每条告警都要有归属和第一步动作。** 写不出"收到后第一件事做什么"的告警，删掉或者降级成看板上的记录项。
2. **分级。** page（立刻叫人）/ ticket（工作时间处理）/ record（只记录），对应三套不同的接收渠道和响应时限。
3. **分组与抑制。** 分组把同一类告警合成一条通知；抑制（inhibit）让根因告警压制症状告警——数据库主库挂了，就不必再收到八个依赖它的服务的错误率告警。
4. **定期看噪声率。** 把"无需人工动作即自动恢复"的告警占比统计出来，超过两成就该动规则了。

路由配置长这样：

```yaml
route:
  receiver: default-team
  group_by: [alertname, cluster]
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
  routes:
    - matchers:
        - severity="page"
      receiver: oncall-pager
      continue: true
    - matchers:
        - severity="ticket"
      receiver: workday-ticket

inhibit_rules:
  - source_matchers:
      - severity="page"
      - alertname="DatabaseDown"
    target_matchers:
      - severity="page"
    equal: [cluster]
```

`group_wait` 是等第一组告警到齐再发通知的窗口，`group_interval` 控制组内后续告警最早多久再发一次，`repeat_interval` 是组内状态一直没恢复时的重复提醒周期。日常演练静默（silence）也要走流程：静默必须带负责人和过期时间，否则一次"临时静默"能掩盖真实故障一整晚。

值班体验的另一半在监控之外。Uptime Kuma 负责"从外面看"，Prometheus 负责"从里面看"，两者不一致本身就是重要信号；postmortem（事后复盘）要写成无责化的格式：时间线、影响面、根因、待改进项，改进项必须有负责人和验收标准。

### 五、怎么读源码：四个仓库，四个带问题去读

**Prometheus** —— 带着"pull 为什么赢了 push"这个问题进去。先看 `main.go` 怎么把配置、TSDB、规则计算、通知串起来，再看 scrape 目录里 target 抓取与 stale（过期）标记的处理，接着看 `tsdb` 目录的 chunk 压缩与保留策略，最后看 `rules` 目录的表达式求值与告警状态机。读完你应该能回答：一个 target 抓不到时，它的指标在查询里长什么样。

**Alertmanager** —— 带着"一条告警从产生到'要不要通知我'之间经历了什么"这个问题进去。看 dispatch 目录怎么组织分组与路由，inhibit 目录怎么判断上游告警抑制下游，silence 目录怎么匹配静默规则。注意分组、路由、抑制三者的执行顺序，理解这个顺序，你才知道自己写的路由为什么没生效。

**bpftrace** —— 带着"我写的这一行会被编译成什么"这个问题进去。看它的 AST 定义与代码生成：探针类型（kprobe、kretprobe、tracepoint、uprobe）分别挂到哪个 hook 上，返回值是怎么拿的（为什么 kprobe 拿不到返回值，必须换成 kretprobe）。读完你就明白为什么生产机上优先用 Profile / Timer 类型探针，而不是每行都 kprobe。

**OpenTelemetry Collector** —— 带着"一条 trace 从 SDK 出发到落进后端，中间被谁改了"这个问题进去。看 receiver / processor / exporter / connector 这四类组件的接口定义，再看 pipeline 目录怎么把它们组装成一张可以并发执行的图，以及重试和背压在哪里发生。这个仓库还有 contrib 目录，绝大多数实际用的组件都在那里。

**Loki** 值得顺手翻一眼 `pkg/storage` 下面的索引实现：它为什么只索引 label、把 log content 存成 chunk 放进对象存储。这个设计决定了你的日志字段该怎么组织——高基数字段放 label 是最常见的性能事故。

### 六、和世界技能大赛云计算赛项怎么接上

赛项里的可观测性考点，集中在"部署完能不能被验收"这件事上。模块 A 的企业服务全栈，评分脚本往往直接用 HTTP 探测你的服务和 HAProxy 后端健康；模块 C 的容器编排里，Deployment 的 readinessProbe / livenessProbe 配错会让滚动更新卡死或者 Pod 被反复重启；模块 D 的公有云部分则要求你会用云厂商自带的监控看指标与告警。韩国赛题那种"响应时间 0.2s / 1.0s""可用率百分比"的阶梯式评分，本质上就是 SLO 阈值——所以上面那套燃尽率的算法，在考场上就是拿分点。

练法很直接：在站内 [cloudlab 实验手册](../cloudlab/README.md) 的环境里，用 Helm 或 docker compose 起一套 Prometheus + Grafana + Alertmanager，对一个 demo 服务配好 probes 和告警规则，然后**故意把它打挂**：停掉后端、制造 5xx、拔掉一条网络链路，观察告警是否按预期触发、分组、抑制。之后再故意写一条没用的告警（CPU 80%），体会一次噪音轰炸。做过一遍，赛场上遇到"服务健康检查"和"监控告警"这类题就是配置题而不是玄学题。

---

## 动手清单

1. [ ] 按 [cloudlab 实验手册](../cloudlab/README.md) 搭一套本地环境，用 Helm 装 Prometheus + Grafana + Alertmanager，验收标准：`curl -s localhost:9090/api/v1/targets` 返回的 target 全部 `health` 为 `up`，Grafana 里能看到内置的 Node Exporter 面板。
2. [ ] 给一个 demo 服务写一条 recording rule 和一条多窗口燃尽率告警规则，存成 YAML，用 `promtool check rules` 验证语法，再用 `promtool test rules` 跑一遍离线用例；然后用 `curl -sG localhost:9090/api/v1/query --data-urlencode "query=..."` 现场算出 5 分钟错误率，验收标准：报错率数字和手工估算一致。
3. [ ] 写一份 Alertmanager 路由配置并提交进仓库：至少 2 条 route（按 severity 分流到不同接收方）、1 条 inhibit_rules（根因压制症状）、1 条静默演练记录；验收标准：故意触发一次上游故障，确认下游症状告警被抑制。
4. [ ] 用 [bpftrace/bpftrace](https://github.com/bpftrace/bpftrace) 写一条统计某进程读写字节数的探针，跑 30 秒拿到输出；再用 [iovisor/bcc](https://github.com/iovisor/bcc) 里的现成脚本复现同一件事，验收标准：两条命令的量级一致。
5. [ ] 给一个服务写一页 runbook：现象 → 判断命令 → 处置动作 → 升级联系人 → 回滚方式；验收标准：交给一个没参与开发的人，照着在测试环境演练一次能完成止损。
6. [ ] 用 [google/slo-generator](https://github.com/google/slo-generator) 或自己的脚本算出该服务 28 天的错误预算分钟数，写进发布评审模板；验收标准：模板里有"当前预算剩余"这一栏和对应的放行规则。
7. [ ] 用 [louislam/uptime-kuma](https://github.com/louislam/uptime-kuma) 探测公网入口和 3 个内部关键依赖，生成状态页并把链接贴进值班频道；验收标准：演练一次"下线后端 → 状态页变红 → 收到通知"。

---

## 自测

1. 团队定了一条告警规则："节点 CPU 使用率超过 80% 就告警"。大促当天 CPU 常年 90%，但 P99 延迟和错误率都在 SLO 内，一晚上响了 40 次。按症状式告警的思路，这条规则该怎么处理？给出至少两个动作，并说明各自解决什么问题。
2. 某服务 SLO 为"滚动 28 天成功率 99.9%"，最近 1 小时实测错误率 0.3%。(a) 算出这段时间的燃尽率；(b) 按多窗口多燃尽率规则，此刻会不会 page？(c) 如果这个 0.3% 持续一整天，结论会变成什么？
3. Alertmanager 路由里 `group_by: [alertname, cluster]`、`group_wait: 30s`、`group_interval: 5m`、`repeat_interval: 4h` 分别控制什么行为？三个 5 分钟内出现的同服务告警，用户会收到几条通知？
4. 为什么 Loki 只索引 label 而 Elasticsearch 建全文倒排索引？这个差别会怎么改变你写日志字段的方式，以及查询该怎么写？
5. 给一个内部订单服务定一个可执行的 SLI：请写出分子、分母、窗口、排除项，并说明为什么目标不取 100%。
6. 值班夜里收到 37 条通知，全部来自同一个应用，但 alertname 有 12 种。给出三个立刻能落地的止损动作，并指出哪些应该改进规则里而不是靠值班人手动处理。

<details>
<summary>参考答案</summary>

1. ① 删除或降级这条规则：CPU 是原因不是症状，《站点可靠性工作手册》主张对用户可见的症状告警，CPU 高时用户其实没感觉到问题，40 次通知纯属噪音。② 如果想保留它，就降级成 dashboard 上的观察项或 ticket 级（工作时间处理），而不是 page 级，并绑定"CPU 持续 10 分钟 > 90% 且同期延迟/错误率已经开始劣化"这类真正可执行的触发条件。③ 更根本的做法是补一条症状式告警（错误率或 P99 延迟超阈值）来覆盖真正的用户影响，把 CPU 告警降为辅助信号。答不出"收到后第一件事做什么"的告警，按告警治理的规则就该删。
2. (a) 允许错误率 = 1 − 0.999 = 0.001，燃尽率 = 0.003 / 0.001 = **3.0 倍**。换算成预算消耗：这 1 小时消耗了 28 天预算的 3.0 × (1/672) ≈ **0.45%**。(b) **不会 page**。多窗口规则要求长窗口与短窗口同时超过阈值，14.4 倍快速燃尽（1 小时/5 分钟）远高于 3.0，连 6 倍的 page 阈值也够不着。(c) 若 0.3% 持续一整天，燃尽率仍是 3.0，此时命中的是"1 天长窗口 + 2 小时短窗口、燃尽率 3 倍、预算消耗约 10.7%"的 **ticket 阈值**——记成工单、工作时间处理，仍然不需要半夜叫人。结论：燃尽率决定"有多急"，预算消耗速度决定"什么时候必须动手"，两者不能只看一个。
3. `group_by` 决定哪些告警算"同一组"（同 alertname、同 cluster 归为一组）；`group_wait` 是收到第一条告警后等待同组告警到齐的窗口，用来把瞬时抖动合并掉；`group_interval` 是组内出现新告警时，最少间隔多久再发一次通知；`repeat_interval` 是组内告警一直没恢复时的重复提醒周期。三个 5 分钟内的同服务告警（alertname 相同、cluster 相同）会被合并成一组通知，用户通常收到 **1 条**（若它们 alertname 不同则按 alertname 分组，会是 3 条）。
4. Loki 只对 label 建索引，log 正文按时间切成 chunk 存进对象存储，查询时先按 label 缩小范围，再扫描 chunk 并做行过滤；Elasticsearch 对全文建倒排索引，任意关键词都能直接命中，代价是索引体积和写入成本更高。对应到实践：Loki 里要把 service、env、level、pod 这类低基数、可枚举的字段放进 label，把 request_id、用户 ID、堆栈这类高基数字段留在正文，写进 label 会把索引撑爆；查询写成 label 精确匹配 + 正则/行过滤，Elasticsearch 则用 query DSL 和聚合做全文检索与统计分析。
5. 示例答案：SLI = 业务成功的订单请求数 ÷ 到达后端且非客户端参数错误的请求数；分子要求 2xx 且订单落库成功；分母剔除 4xx 中的参数错误、剔除用户主动取消；窗口取滚动 28 天；另约定计划内维护窗口整体剔除并在公告中说明。不取 100% 的理由有两条：一是 100% 意味着零错误预算，任何一次小抖动就直接耗尽预算，错误预算这种机制就失去意义，也无法区分"极小错误率"和"完全没有故障"；二是 100% 在工程上不可达成，目标定成 100% 只会让团队放弃这个指标，而不是把系统做得更好。合理做法是取一个"比现状高一档、且团队敢承诺"的档位，例如 99.9%。
6. 止损动作：① 在 Alertmanager 里对该应用建一条带负责人和过期时间的静默（silence），立刻止住通知洪水，同时保留记录；② 检查是否存在一个根因告警（数据库、网络、证书、依赖服务），把精力放在根因上，症状告警用 inhibit_rules 抑制；③ 通知相关团队/上游服务方，确认影响范围与恢复动作。应该改进规则里的部分：把 12 条原因式告警收敛成 1～2 条症状式告警（错误率、延迟），把同服务的告警按 cluster + alertname 分组并调大 group_interval；对无法执行的告警直接删除或降级为 ticket；把这次"根因告警 vs 症状告警"的对应关系写成 inhibit_rules，下次自动生效，而不是靠值班人夜里手工判断。

</details>

---

## 延伸资源

- [prometheus/prometheus](https://github.com/prometheus/prometheus) —— 指标与告警规则的事实标准，SLO 与错误预算计算的地基
- [prometheus/alertmanager](https://github.com/prometheus/alertmanager) —— 把告警变成可值班的东西：分组、路由、抑制、静默四件套
- [open-telemetry/opentelemetry-specification](https://github.com/open-telemetry/opentelemetry-specification) —— 先读规范再读实现，避免各厂商字段语义打架
- [bpftrace/bpftrace](https://github.com/bpftrace/bpftrace) —— 一行一条的内核追踪语言，值班现场最省事的工具
- [google/slo-generator](https://github.com/google/slo-generator) —— 把 SLI/SLO/错误预算/燃尽率算成流水线里的一条命令
- [redbearder/The-Site-Reliability-Workbook-CHS](https://github.com/redbearder/The-Site-Reliability-Workbook-CHS) —— 《站点可靠性工作手册》中文版，本文多窗口燃尽率规则的出处
- [samber/awesome-prometheus-alerts](https://github.com/samber/awesome-prometheus-alerts) —— 现成告警规则集，先抄一遍再按自己的服务裁剪
- [michaelkkehoe/awesome-sre-cheatsheets](https://github.com/michaelkkehoe/awesome-sre-cheatsheets) —— 值班应急速查表，凌晨三点用得上
- [dastergon/awesome-sre](https://github.com/dastergon/awesome-sre) —— SRE 领域资源总表，用来补知识面而不是用来查答案
- [grafana/grafana](https://github.com/grafana/grafana) —— 统一查询与看板层，指标、日志、追踪的汇合点
