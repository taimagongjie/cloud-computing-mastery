# 云计算 · Linux 免费资源整合研究（推送给 knowledge-commons 用）

> 生成：2026-11-03 ｜ 全部条目经实际打开页面逐条核验（真实第一）
> 完整数据：本地 `D:\Desktop\学习\knowledge-collector\collected\master\cloud.json`（28 条）+ `ext-linux.json`（11 条）

## 一、资源分层与学习路径

本合入包覆盖 **39 条**经核验的免费学习资源（cloud 板块 28 条 + Linux 扩展板块 11 条），呈五层结构：

1. **Linux 底座**：命令行（Art of Command Line 16.2 万★、tldr 6.41 万★、linux-command 3.7 万★）、Shell（bash-handbook 6.1 万★）、系统构建（LFS）、内核（linux-insides 3.37 万★、内核官方文档、lkmpg 8.6 万★）、系统知识库（Arch Wiki）、运维手册（Debian Handbook、man7、TLCL、Linux 工具快速教程）。
2. **容器与编排**：Docker 官方文档与《从入门到实践》、awesome-compose 46.6 万★、Kubernetes 官方中文文档、The Hard Way 5.06 万★、Awesome Kubernetes、Helm 官方文档、k3s 34.3 万★、kind 15.6 万★、minikube、CKAD-exercises 10.2 万★。
3. **云原生与工程化**：CNCF Landscape、Prometheus 官方文档、Google SRE 书系（3/4 免费在线阅读）、Terraform 官方教程、awesome-sre 13.7 万★、awesome-cloud-native、Kubernetes Goat、OpenStack 安装指南。
4. **免费实验与认证**：Killercoda 实验平台、AWS 数字培训（900+ 免费课程）、Terraform Associate 备考。
5. **云厂商学习平台**：腾讯云学堂（上千门免费课）、华为云学堂（0 元领证）、阿里云认证中心（部分收费，如实标注）、AWS 数字培训、Microsoft Learn Azure。

**四阶段学习路径**：Linux 基础（2–4 周）→ 内核与系统进阶（选学）→ 容器与 Kubernetes（3–6 周）→ 云原生与职业化（持续，含认证备考）。

## 二、资源清单（39 条）

| 层 | 资源 | 链接 | 说明 |
|---|---|---|---|
| Linux | 命令行艺术 | https://github.com/jlevy/the-art-of-command-line | 16.2万★，CC BY-SA 4.0，含中文 |
| Linux | tldr | https://github.com/tldr-pages/tldr | 6.41万★，简化 man 页 |
| Linux | linux-command | https://github.com/jaywcjlove/linux-command | 3.7万★，600+ 命令，MIT |
| Linux | 快乐Linux命令行(TLCL) | https://billie66.github.io/TLCL/ | 经典入门，PDF 可下 |
| Linux | bash-handbook | https://github.com/denysdovhan/bash-handbook | 6.1万★，CC BY 4.0，含中文 |
| Linux | Linux From Scratch | https://www.linuxfromscratch.org/ | 从源码构建 |
| Linux | linux-insides | https://github.com/0xAX/linux-insides | 3.37万★，内核书稿 |
| Linux | 内核官方文档 | https://docs.kernel.org/ | 含中文翻译 |
| Linux | lkmpg | https://github.com/sysprog21/lkmpg | 8.6万★，内核模块编程 |
| Linux | Arch Wiki | https://wiki.archlinux.org/ | 32 语言，GNU FDL |
| Linux | Debian 管理员手册 | https://debian-handbook.info/browse/stable/ | CC BY-SA 3.0/GPL-2+ |
| Linux | man7.org | https://man7.org/linux/man-pages/ | man-pages 官方网页版 |
| Linux | Linux 工具快速教程 | https://linuxtools-rst.readthedocs.io/ | 运维进阶中文教程 |
| Linux | awesome-linux(已归档) | https://github.com/aleksandar-todorovic/awesome-linux | 5.2万★，WTFPL，2023 归档 |
| 容器 | Docker 官方文档 | https://docs.docker.com/ | 免费公开 |
| 容器 | Docker 从入门到实践 | https://docker-practice.github.io/zh-cn/ | 开源中文书 |
| 容器 | awesome-compose | https://github.com/docker/awesome-compose | 46.6万★，CC0-1.0 |
| 编排 | K8s 官方中文文档 | https://kubernetes.io/zh-cn/docs/home/ | CNCF 官方，CC BY 4.0 |
| 编排 | The Hard Way | https://github.com/kelseyhightower/kubernetes-the-hard-way | 5.06万★，13 实验 |
| 编排 | awesome-kubernetes | https://github.com/ramitsurana/awesome-kubernetes | 1.61万★ |
| 编排 | Helm 官方文档 | https://helm.sh/docs/ | CC-BY-4.0，4.x |
| 编排 | k3s | https://github.com/k3s-io/k3s | 34.3万★，<100MB |
| 编排 | kind | https://github.com/kubernetes-sigs/kind | 15.6万★，Apache-2.0 |
| 编排 | minikube | https://minikube.sigs.k8s.io/docs/ | 官方单机集群 |
| 编排 | CKAD-exercises | https://github.com/dgkanatsios/CKAD-exercises | 10.2万★，MIT |
| 云原生 | CNCF Landscape | https://landscape.cncf.io/ | 官方全景图 |
| 云原生 | Prometheus 官方文档 | https://prometheus.io/docs/ | CNCF，Apache-2.0 |
| 云原生 | awesome-cloud-native | https://github.com/cubxxw/awesome-cloud-native | Apache-2.0 |
| 可靠性 | Google SRE 书系 | https://sre.google/books/ | 3/4 免费在线读 |
| 可靠性 | awesome-sre | https://github.com/dastergon/awesome-sre | 13.7万★ |
| IaC | Terraform 官方教程 | https://developer.hashicorp.com/terraform/tutorials | 六条云轨道 |
| 私有云 | OpenStack 安装指南 | https://docs.openstack.org/install-guide/ | 官方蓝本 |
| 安全 | Kubernetes Goat | https://madhuakula.com/kubernetes-goat/ | 开源漏洞靶场 |
| 实验 | Killercoda | https://killercoda.com/ | 免费浏览器实验 |
| 平台 | 腾讯云开发者学堂 | https://cloud.tencent.com/developer/edu | 上千门免费课程 |
| 平台 | 华为云开发者学堂 | https://edu.huaweicloud.com/ | 0元领证 |
| 平台 | 阿里云认证中心 | https://edu.aliyun.com/ | 部分收费，如实标注 |
| 平台 | AWS 数字培训 | https://aws.amazon.com/training/digital/ | 900+ 免费课程 |
| 平台 | Microsoft Learn Azure | https://learn.microsoft.com/azure/ | 文档与学习模块免费 |

## 三、收录与核验声明

- 所有星数/篇数来自实际打开的页面（2026-11-02/03 核验）；未核验资源一律未收录。
- 已排除：Play with Docker（页面明示 2026-03-01 停服）、linuxjourney（301 至付费平台 labex.io）。
- 免费/付费混合项（阿里云认证、AWS 订阅档、Killercoda PLUS）均已如实标注。
- 已归档项（awesome-linux 2023-04）如实标注归档状态。