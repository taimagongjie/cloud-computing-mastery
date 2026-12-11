# AWS 在线环境 · 账号备忘

> ⚠️ **2026-12-05 更正：本届省赛考 PVE + CentOS 运维，AWS 这条世赛选拔线不考，本备忘仅作历史记录，不要再去注册/折腾 AWS 账号。** 主练习场是 `../云计算比赛/` 本地模拟器。

> 最后更新：2026-12-05

## 走的路线与结论

| 路线 | 状态 | 卡点 |
|---|---|---|
| 完整 AWS root 账号 | ❌ 已放弃 | 强制手机验证器扫码（MFA）；本机无指纹、无安全密钥 |
| AWS Educate 免费实验室 | ⚠️ 注册被拒 | 服务端返回 “We are unable to create this account”；表单能填，但提交时验证码（reCAPTCHA）令牌为空，且个人 QQ 邮箱域名可能被风控 |
| Builder Center / Builder ID | ✅ 已登录社区站 | 会话有效期到 2027-12；当前身份邮箱 **example@example.com**（与早先提供的 example@example.com 不一致，需本人确认是不是自己的号）。注意：Builder Center 只是社区/学习站，**不等于 AWS 控制台，不直接发真机沙盒**；209 个讲习会多为直播或进阶，沙盒按场次发放 |
| 本地练习场（moto 模拟器） | ✅ 可用 | 不依赖任何在线账号，断网可练；任务 01–05 已全部实测 100/100 |

## Educate 表单已填内容（2026-12-05）

- 注册页：https://www.awseducate.com/Registration （选 **Learn cloud skills**）
- 邮箱：`example@example.com`
- 姓名：迎奥 / 崔
- 地区：China · Shandong · Weifang
- 出生：July 2008
- 语言：Chinese (Simplified)
- 备注：证件号、手机号表单用不到，**未记录到任何文件**。

## 下次再试在线环境时的顺序

1. 换干净浏览器窗口（或无痕）重新打开 Educate 注册页；
2. 若仍报错，改走 Builder Center（https://builder.aws.com/learn/students ）用 Builder ID 注册；
3. 走到验证码 → 本人完成；邮箱验证码 → 本人去 QQ 邮箱点链接/填码；
4. 验证通过后设置登录密码，补记到本文件；
5. 登录后先找 Getting Started with EC2 / VPC / S3 入门实验室。

## 本地练习场（主力，不依赖在线账号）

- 目录：`awslab\`；启动：`pwsh .\awslab.ps1 start`；判分脚本在同目录。
- 已闭环：任务 01 VPC、02 EC2、03 S3/EFS（均实测 100/100）。
- 待补：04 ELB+TG+ASG、05 RDS；之后 6 小时全真模拟卷 + 一页纸速查卡。
