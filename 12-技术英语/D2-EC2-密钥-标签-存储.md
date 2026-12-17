# D2 · EC2 / 密钥 / 标签 / 存储（技术英语 20 分钟）

> 对齐 `07-备赛与进阶/零基础7天冲刺与模拟考环境设计.md` §5.3 **D2**。
> 节奏：术语 5 分钟 → 短句 7 分钟 → 题干 6 分钟 → 清单 2 分钟。
> 句子为按 AWS 控制台 / 文档句式**自写**的练习句。

**今日一句话目标**：能用英文说清 EBS / S3 / EFS 各一句话，并解释样题为什么用 EFS 存日志。

---

## 1. 术语表（8 个）

| # | 英文 | 音标（美音） | 读音提示 | 中文 | 比赛场景例句 |
|---|---|---|---|---|---|
| 1 | key pair | /kiː per/ | **kiː** 配儿 | 密钥对 | Create the key pair before you launch the first instance. |
| 2 | instance type | /ˈɪnstəns taɪp/ | **因**-斯藤斯 太普 | 实例规格 | Choose an instance type that fits the workload; do not oversize it. |
| 3 | launch template | /lɔːntʃ ˈtempleɪt/ | 劳恩吃 **坦**-普累特 | 启动模板 | Save the AMI, instance type and security group in one launch template. |
| 4 | tag | /tæɡ/ | 泰格 | 标签 | Add a `Name` tag to every instance, plus `Env` and `Owner`. |
| 5 | EBS volume | /ˌiː biː ˈes ˈvɑːljuːm/ | 伊-比-艾斯 **哇**-留姆 | 块存储卷 | Attach one EBS volume to one instance; it cannot be shared. |
| 6 | S3 bucket | /ˌes ˈθriː ˈbʌkɪt/ | 艾斯-**θriː** 巴-kit | 对象存储桶 | Upload the logs to an S3 bucket for long-term storage. |
| 7 | EFS file system | /ˌiː ef ˈes faɪl ˈsɪstəm/ | 伊-艾弗-艾斯 | 共享文件系统 | Mount the EFS file system on all web servers so they share the same logs. |
| 8 | snapshot | /ˈsnæpʃɑːt/ | **斯奈普**-肖特 | 快照 | Take a snapshot before you change the volume. |

> 加练词：`precompiled binary` 预编译二进制（样题硬约束）/ `status check` 状态检查 / `AMI` 机器镜像。

---

## 2. 十句精读（加粗 = 关键词）

1. **Create** a **key pair** before you launch the instance, and keep the **private key** file safe.
2. **Convert** the `.pem` file to `.ppk` with **PuTTYgen** if you connect with **PuTTY**.
3. **Choose** an **instance type** that fits the workload; do not **oversize** it.
4. Add a **Name** tag to **every** resource, and add `Env` and `Owner` tags as well.
5. **Attach** an **EBS volume** to **a single** instance; it cannot be **shared**.
6. **Upload** the log files to an **S3 bucket** for long-term storage.
7. **Mount** the **EFS file system** on all web servers so they share the same logs.
8. The server is a **precompiled binary**; do **not modify** or **recompile** it.
9. **Take** a **snapshot** before you change the volume.
10. **Verify** that the instance is **running** and that its **status checks** have **passed**.

### 关键词 → 考点

| 关键词 | 词性 / 读法 | 在题里的作用 |
|---|---|---|
| key pair / private key | 名词 | 私钥只下一次，丢了只能重建实例 |
| Convert ... to ... | 动词短语 | 考点在格式：PuTTY 要 `.ppk`，OpenSSH 要 `.pem` |
| instance type | 名词 | 规格题；样题未规定机型，别当官方指定背 |
| every | 限定词 | 架构 1 分原话：`every` instance 都要标签，漏一台就是 0 |
| a single / cannot be shared | 数量 + 否定 | EBS 的判定句，多机共享需求直接排除 EBS |
| upload / mount | 动词 | S3 是 upload，EFS 是 mount，动词区分存储类型 |
| precompiled / recompile | 形容词 + 动词 | 样题禁止改源码、禁止重编译，只改配置文件 |
| status checks | 名词 | 自验用语：`2/2 checks passed` 才算真起来 |

### 一个必须会说的对比句

`EBS is attached to one instance, S3 stores objects over HTTP, and EFS is mounted by many instances at the same time.`

---

## 3. 英文题干练习（5 题）

### Q1

**Stem**：Five web servers must **read and write the same log directory**. Which storage should you use?

A. One EBS volume attached to all five
B. Instance store
C. An EFS file system mounted on all five
D. An S3 bucket mounted as a disk

**答案**：C
**关键词**：`same log directory` + 五台同时读写 → 共享文件系统 = EFS。
**自检**：选 A 是把 EBS 当网盘；EBS 一块卷只能挂一台（同 AZ）。

### Q2

**Stem**：What is a **launch template** used for?

A. Storing private keys
B. Defining the instance configuration so you can launch identical instances repeatedly
C. Monitoring CPU usage
D. Routing traffic between subnets

**答案**：B
**关键词**：`repeatedly` / `identical` → 模板 = 可重复。
**自检**：选 A 是把它和 key pair 混了；模板里可以引用密钥，但不"存"密钥。

### Q3

**Stem**：The task requires tags on **all** EC2 instances. Which action **fails** the architecture point?

A. Adding `Name`, `Env` and `Owner` to every instance
B. Adding only `Name` to every instance
C. Leaving **one** instance untagged
D. Adding tags at launch time

**答案**：C
**关键词**：`all` 对 `one ... untagged` → 漏一台即失败。
**自检**：选 B 的人要记住：`Name` 是必需项，`Env`/`Owner` 是建议项，两项都不至于 0 分。

### Q4

**Stem**：Which file do you need to connect to the instance with **PuTTY**?

A. `.pem`　B. `.ppk`　C. `id_rsa.pub`　D. `.cer`

**答案**：B
**关键词**：`PuTTY` → `.ppk`；`OpenSSH` → `.pem`。
**自检**：选 A 是 Linux / `ssh -i` 的习惯，PuTTY 不认。

### Q5

**Stem**：The task says the server is a **precompiled binary**. What should you do?

A. Modify the source code and rebuild it
B. Recompile it with a newer compiler
C. Only edit its configuration file and run it
D. Delete it and write your own server

**答案**：C
**关键词**：`precompiled` + `do not modify or recompile` → 只能配置和启动。
**自检**：选 A/B 是直接违规；样题明确"禁改禁编译"，改了可能直接判 0。

---

## 4. 今日复习清单

- [ ] 8 个术语能读出来，重点 EBS / EFS / S3 三个缩写不要混
- [ ] 能用英文一句话区分三者（见上面「必须会说的对比句」）
- [ ] 能说出为什么样题用 EFS 存 log：`All web servers must share the same log files.`
- [ ] 记得 `.pem` 与 `.ppk` 的转换工具叫 **PuTTYgen**
- [ ] 5 题全对；错的题写一句英文错因
- [ ] 说一遍今天的架构自查项：`Every EC2 instance has a Name tag.`

---

## 5. 明日衔接

D3 是负载均衡与自动伸缩，先记住两个词：**target group**（目标组）和 **health check**（健康检查）。明天的核心链路是 `503 → healthy host count → health check path`。

返回：[12-技术英语 总览](README.md) · [术语总表](术语总表.md) · [D1](D1-赛制与网络地基.md) · [D3](D3-负载均衡与自动伸缩.md)
