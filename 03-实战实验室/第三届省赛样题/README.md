# 第三届省赛样题 · 训练实验室

> 复刻官方样题的 **Server 行为**（5 并发 / 200 / 503 / MySQL 缓存 / EFS 日志），让你在本地把业务跑通，再上 AWS 搭架构。
> 对应文档：[`67_第三届省赛·样题复现与压测.md`](../../02-全领域课程/09-竞赛专题/67_第三届省赛·样题复现与压测.md)
> ⚠️ 这是**训练用复刻**，不是官方比赛 Server；官方二进制赛场才给。

---

## 快速开始（Docker）

```bash
cd 03-实战实验室/第三届省赛样题
docker compose up -d --build
curl -i http://localhost:8080/health
python loadtest.py --url http://localhost:8080/ --concurrency 5 --total 50
python loadtest.py --url http://localhost:8080/ --concurrency 50 --total 500
```

## 快速开始（本机 Python + 本机 MySQL）

```bash
pip install -r requirements.txt
# 改 config.yaml 里的 db 配置，或：
export GD_DB_HOST=127.0.0.1 GD_DB_USER=root GD_DB_PASSWORD=你的密码
python server.py --config config.yaml
```

没有 MySQL 也能跑：`db.host` 留空时服务照常返回 200（日志标 `db_down`），只是缓存不生效。

---

## 文件说明

| 文件 | 用途 | 对应比赛环节 |
|---|---|---|
| `server.py` | 复刻 Server：信号量限流、队列、503、MySQL 缓存、日志 | 服务功能搭建 |
| `config.yaml` | 端口 / 并发 / 队列 / DB / 日志目录 | 配置文件启动 |
| `init.sql` | `test.RdsKillsTest`（含主键，缓存才生效） | 附录 1 |
| `docker-compose.yml` / `Dockerfile` | 本地一键起 MySQL + App | 本地演练 |
| `loadtest.py` | 并发压测，统计 200/503 与 P50/P95/P99 | 验证弹性 |
| `cloudserver.service` | systemd unit | 开机自启 |
| `user-data.sh` | EC2 初始化：装依赖、挂 EFS、起服务 | 启动模板 |
| `vpc-create.sh` | AWS CLI 建 VPC / 4 子网 / IGW / NAT / 4 SG | 网络资源划分 |
| `asg-policy.json` | ASG 目标追踪策略（CPU 50%） | 集群自动伸缩 |
| `score-check.sh` | 用 AWS CLI 自查架构分（只读） | 架构分自查 |

---

## 行为对照官方技术细节

| 官方描述 | 本实验的实现 | 验证方法 |
|---|---|---|
| 最多同时处理 5 个请求 | `BoundedSemaphore(5)` | 并发 50 时出现 503 |
| 超过排队，积压过多返回 503 | `queue_limit: 20` | 日志 `503 queue_full` |
| 正常返回 200 | `/` 与 `/health` | `curl -I` |
| MySQL 存重复请求，命中加分 | `SELECT` 命中 → 直接返回 | 第二次同 id 更快，`X-Cache: HIT` |
| EFS 集中日志 | `log_dir` 指向挂载点 | `tail -f /mnt/efs/logs/app.log` |

---

## 在 AWS 上跑通的最小路径

```bash
export AWS_REGION=us-east-1
bash vpc-create.sh              # 记下输出的子网/SG
# 控制台：RDS（私有子网组，sg-db）→ 执行 init.sql
# 控制台：EC2（私有子网 1a，sg-web）→ 上传代码 → systemctl enable --now
# 控制台：ALB（2 公有子网）→ 目标组 8080 /health
# 控制台：启动模板（user-data.sh）→ ASG（2 私有子网，min2 max6）→ 绑策略
bash score-check.sh
```

---

## 注意

- `vpc-create.sh` 会**真实创建 AWS 资源**。练完在控制台删掉，或 `aws ec2 describe-*` 找出来删；不删会持续计费（NAT 网关按小时收费最贵）。
- `score-check.sh` 只读，不产生费用。
- `user-data.sh` 里的 `EFS_ID`、`RDS_HOST`、`RDS_PASS` 必须替换成你自己的。
- 官方比赛禁止使用 AI、禁止带 U 盘；这些脚本是为了让你**练到不用查**，不是让你带进场。
