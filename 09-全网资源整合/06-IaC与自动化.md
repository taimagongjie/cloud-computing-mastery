# IaC 与自动化

## Terraform

- [Terraform 文档](https://developer.hashicorp.com/terraform)
- [官方教程](https://developer.hashicorp.com/terraform/tutorials)
- [Terraform Registry](https://registry.terraform.io/) — Provider 与模块市场

## Ansible

- [Ansible 文档](https://docs.ansible.com/)
- 入门顺序：inventory → ad-hoc 命令 → playbook → roles → 常用模块（yum/apt/copy/template/service）

## 其他 IaC

- [Pulumi 文档](https://www.pulumi.com/docs/)（用 Python/TS/Go 写 IaC）
- CloudFormation（AWS 原生，见 `02-全领域课程/03-核心技术与架构`）

## CI/CD

- [GitHub Actions 文档](https://docs.github.com/en/actions)
- [GitLab CI](https://about.gitlab.com/)（文档 https://docs.gitlab.com/）

## 学习建议

| 阶段 | 目标 |
|---|---|
| 入门 | 用 Terraform 创建一台 EC2 + 安全组，`plan` / `apply` / `destroy` 跑通 |
| 进阶 | 模块化、state 管理（远端后端）、多环境 |
| 精通 | 结合 CI 做自动 plan/apply，配合 Terragrunt 或 Atlantis |
