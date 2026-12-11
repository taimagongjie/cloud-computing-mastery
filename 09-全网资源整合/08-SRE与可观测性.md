# SRE 与可观测性

## SRE 必读书（官方免费在线版）

- [Google SRE Books](https://sre.google/books/)：
  - 《Site Reliability Engineering》— SRE 的圣经
  - 《The Site Reliability Workbook》— 带实操
  - 《Building Secure and Reliable Systems》

## 可观测性三件套

- Metrics（指标）：
  - [Prometheus 文档](https://prometheus.io/docs/)
  - [Grafana 文档](https://grafana.com/docs/)
- Logging（日志）：ELK / Loki（Grafana 生态）
- Tracing（链路追踪）：[OpenTelemetry 文档](https://opentelemetry.io/docs/)

## 混沌工程

- [Chaos Mesh](https://chaos-mesh.org/) — K8s 混沌工程平台
- AWS Fault Injection Service（见 AWS 文档）

## 关键指标与告警

- USE 方法：Utilization、Saturation、Errors（资源视角）
- RED 方法：Rate、Errors、Duration（服务视角）
- SLO / SLI / 错误预算：先定 SLO，再定告警

## 练习

1. 用 docker-compose 起 Prometheus + Grafana，监控一台本机服务。
2. 给 K8s 集群装 kube-prometheus-stack，观察 Pod 指标。
3. 给一个服务定义 SLI（成功率、延迟）并算错误预算。
