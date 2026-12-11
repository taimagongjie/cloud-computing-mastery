# 01 · 从内核到终端：把 Linux 拆开看

> 世界技能大赛云计算赛项的 Module A 有 52 个评分点，备份脚本、fstab、SSH 证书、systemd 服务全落在这一层；云原生那部分跑得再高，底下还是同一套内核。本篇把 26 个开源仓库摊成一张能用的地图：谁负责什么、什么时候该翻它、带着什么问题读源码。概念补齐见 [云计算知识体系 · 01 基础](../knowledge/01-基础-Linux与操作系统.md)，评分点口径见 [云计算知识体系 · 11 竞赛实战指南](../knowledge/11-竞赛实战指南.md)，网络那一半留给 [02 · 网络协议与抓包](02-网络协议与抓包.md)。

---

## 学习目标

读完本篇，你应该能：

1. 在 /proc 与 /sys 里定位任意进程的 PID、cgroup、挂载点与阻塞原因，解释"load average 很高但 CPU 很闲"这类矛盾；
2. 写出一个带依赖、Restart 策略与资源限制的 systemd unit，并用 systemctl 与 journalctl 两端验证；
3. 说清 systemd 的 target、socket activation 与容器里 PID 1 的差别，并解释生产容器为什么常加 `--init`；
4. 复述 CFS 调度器里 vruntime 的更新公式，用权重表算出"改一个 nice 值，CPU 份额怎么变"；
5. 用 fd + ripgrep + fzf 在陌生代码库里三分钟内找齐一个函数的全部调用点；
6. 在 xv6 源码里走通 trap → scheduler → context switch 的链路，并指出它与 Linux CFS 的三处不同；
7. 配好并验证 OpenSSH 证书登录，说清它与 authorized_keys 的差别；
8. 用 tmux + Neovim + atuin 跑完一次可回溯的服务器排障，并把过程沉淀成 runbook。

---

## 正文

### 一、地图：26 个仓库分属四层

把这 26 个仓库平铺着读，是最容易把时间烧光的方式。它们其实分四层，混读会互相干扰：

- **内核层**：[torvalds/linux](https://github.com/torvalds/linux) 是唯一权威源，254076★。任何"内核到底怎么调度、fork 为什么慢"的追问，最终都要落回它。
- **系统服务层**：systemd、OpenSSH、curl、Git 决定机器开机之后干什么、谁被允许进来、请求怎么出去、变更怎么回溯。
- **教材层**：xv6、writing-an-os-in-rust、500lines、aosabook 用几百行代码把内核概念摊开给你看，读完再回头看 Linux 内核会轻很多。
- **工作流层**：Neovim、fzf、lazygit、ripgrep、fd、tmux、starship、atuin、btop、Nushell、fish、zsh、Gum、Alacritty 是终端里的兵器，不改系统行为，但决定你一小时能干多少评分点。

下表是全量清单。星数与最后推送日期取自同一份 GitHub API 快照；许可证栏写"见仓库"的，表示 API 没有识别出 SPDX 标识（多为多许可或自定义条款），实际引用前请打开仓库的 LICENSE 文件确认。

| 仓库 | ★ 星数 | 许可证 | 语言 | 最后推送 | 一句话定位 | 什么时候该翻它 |
|---|---|---|---|---|---|---|
| [torvalds/linux](https://github.com/torvalds/linux) | 254076 | 见仓库 | C | 2026-11-01 | Linux 内核源码树，内核行为的唯一权威出处 | 被追问"内核凭什么这么做"的时候 |
| [neovim/neovim](https://github.com/neovim/neovim) | 103298 | 见仓库 | Vim Script | 2026-11-02 | 可编程编辑器，Lua 配置 + LSP 支持 | 要写速查表、批量化改配置时 |
| [junegunn/fzf](https://github.com/junegunn/fzf) | 83914 | MIT | Go | 2026-10-29 | 命令行模糊查找器 | 命令历史太长、路径记不清时 |
| [jesseduffield/lazygit](https://github.com/jesseduffield/lazygit) | 83591 | MIT | Go | 2026-10-31 | 终端里的 Git 图形界面 | 服务器上改配置怕改错时 |
| [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep) | 69626 | Unlicense | Rust | 2026-10-27 | 递归正则搜索，默认遵守 .gitignore | 在陌生代码库里定位实现时 |
| [alacritty/alacritty](https://github.com/alacritty/alacritty) | 66105 | Apache-2.0 | Rust | 2026-10-26 | OpenGL 加速的终端模拟器 | 本地终端卡顿、想要更干净的渲染时 |
| [git/git](https://github.com/git/git) | 64114 | 见仓库 | C | 2026-11-02 | Git 官方源码镜像（publish-only） | 搞不清 index/reflog 到底存了什么时 |
| [starship/starship](https://github.com/starship/starship) | 60555 | ISC | Rust | 2026-11-01 | 跨 shell 统一提示符 | 反复切环境、怕连错机器时 |
| [tmux/tmux](https://github.com/tmux/tmux) | 50108 | ISC | C | 2026-11-01 | 终端复用器，SSH 断线不掉会话 | 长任务、远程排障必开 |
| [sharkdp/fd](https://github.com/sharkdp/fd) | 44919 | Apache-2.0 | Rust | 2026-11-01 | find 的现代替代，递归按名字找文件 | 记不住 find 的参数时 |
| [curl/curl](https://github.com/curl/curl) | 43349 | 见仓库 | C | 2026-11-01 | HTTP/1.1、HTTP/2、HTTP/3 客户端与 libcurl | 想知道握手细节、证书怎么校验时 |
| [nushell/nushell](https://github.com/nushell/nushell) | 40761 | MIT | Rust | 2026-11-01 | 结构化 shell，管道里流的是表格 | 要把输出做成可解析的表格时 |
| [aristocratos/btop](https://github.com/aristocratos/btop) | 35211 | Apache-2.0 | C++ | 2026-10-28 | 终端里的图形化资源监视器 | 一眼判断 CPU/内存/IO 瓶颈时 |
| [fish-shell/fish-shell](https://github.com/fish-shell/fish-shell) | 34389 | 见仓库 | Rust | 2026-10-27 | 开箱即用自动补全的友好 shell | 新人上手或给队友做环境时 |
| [atuinsh/atuin](https://github.com/atuinsh/atuin) | 32173 | MIT | Rust | 2026-11-02 | 可搜索、可同步的 shell 历史 | 需要还原"我当时敲了什么"时 |
| [aosabook/500lines](https://github.com/aosabook/500lines) | 29573 | 见仓库 | JavaScript | 2023-08-19 | 每篇 500 行讲透一个系统级主题 | 想低成本建立系统直觉时 |
| [charmbracelet/gum](https://github.com/charmbracelet/gum) | 24553 | MIT | Go | 2026-11-01 | 给 shell 脚本配交互式选择框与密码输入 | 写自动化脚本需要人确认时 |
| [uutils/coreutils](https://github.com/uutils/coreutils) | 24321 | MIT | Rust | 2026-11-02 | GNU coreutils 的跨平台 Rust 重写 | 想学系统调用怎么用时 |
| [systemd/systemd](https://github.com/systemd/systemd) | 16979 | GPL-2.0 | C | 2026-11-01 | 现代 Linux 的 init 与服务管理中枢 | 写 unit、排查"服务起不来"时 |
| [mit-pdos/xv6-riscv](https://github.com/mit-pdos/xv6-riscv) | 10732 | 见仓库 | C | 2026-10-26 | MIT 课程用的 RISC-V 教学内核 | 想一小时内读完整个内核时 |
| [zsh-users/zsh](https://github.com/zsh-users/zsh) | 4327 | 见仓库 | C | 2026-11-01 | Z shell 源码镜像 | 玩交互式高级特性时 |
| [openssh/openssh-portable](https://github.com/openssh/openssh-portable) | 4074 | 见仓库 | C | 2026-10-31 | 可移植版 OpenSSH，证书登录的实现处 | 配 SSH 证书、查登录失败原因时 |
| [landley/toybox](https://github.com/landley/toybox) | 3161 | 0BSD | C | 2026-10-06 | 极小的多合一 Unix 工具集 | 想知道"极简系统怎么做"时 |
| [rustcc/writing-an-os-in-rust](https://github.com/rustcc/writing-an-os-in-rust) | 2264 | 见仓库 | Rust | 2023-06-23 | 《使用 Rust 编写操作系统》中文译本 | 从零实现一遍内核时 |
| [mirror/busybox](https://github.com/mirror/busybox) | 2192 | 见仓库 | C | 2024-09-25 | BusyBox 镜像，嵌入式最小系统 | 排查 Alpine/IoT 镜像行为时 |
| [aosabook/aosabook](https://github.com/aosabook/aosabook) | 1449 | 见仓库 | HTML | 2025-08-30 | 《开源软件架构》四卷 | 想听作者解释"为什么这么设计"时 |

### 二、内核与系统本体：答案都写在代码里

**[torvalds/linux](https://github.com/torvalds/linux)**（254076★，C，最后推送 2026-11-01）不要通读，它有三千多万行。可行的读法是沿启动链走：引导代码把控制权交给 `start_kernel`，它初始化内存管理、调度器与其余子系统，再拉起第一个用户态进程；之后由 init 接管。想回答"进程为什么没抢到 CPU"，就去调度器目录找 CFS 的实体；想回答"fork 为什么慢"，就顺着进程创建与地址空间复制的路径走。内核把 CPU 亲和性、cgroup、调度类都做成可配置接口，`/sys` 下的那些节点就是这些接口的影子——读源码和读 `/sys/fs/cgroup` 是一件事的两面。

**[systemd/systemd](https://github.com/systemd/systemd)**（16979★，GPL-2.0，C，2026-11-01，v262.1）一个仓库里塞了六个角色：PID 1、journald、logind、networkd、resolved、timesyncd。日常最常打交道的是它的 unit 状态机与依赖解析，以及 journald 的日志流——`systemctl status` 末尾那几行就是 journald 给的。容器里 PID 1 常换成它或 tini，负责转发信号与回收僵尸进程。

**[uutils/coreutils](https://github.com/uutils/coreutils)**（24321★，MIT，Rust，2026-11-02）是 GNU coreutils 的跨平台重写，每个命令一个 crate，代码量小、依赖清晰。想学系统调用，这是最省力的样本：读 ls、cat、cp 三个实现，就能把 openat、stat、read、write、rename 的用法与错误处理看全；Rust 版错误提示比 GNU 版友好，还能交叉编译到别的架构。

**[landley/toybox](https://github.com/landley/toybox)**（3161★，0BSD，C，2026-10-06）与 **[mirror/busybox](https://github.com/mirror/busybox)**（2192★，见仓库，C，2024-09-25）代表"把一整套 Unix 工具塞进几 MB"这条路线，toybox 是 BusyBox 的现代替代，代码风格更干净。理解它们能回答两个实战问题：为什么 Alpine 镜像这么小，以及为什么有些容器里的 `ps` 用起来不一样。

**[openssh/openssh-portable](https://github.com/openssh/openssh-portable)**（4074★，见仓库，C，2026-10-31）是 Module A 的 SSH 证书评分点背后的实现。证书登录与 authorized_keys 的差别在代码里很清楚：前者多了一级 CA 信任链，客户端证书由 CA 签发、有效期与用途写在证书扩展里，服务端只信自己的 CA。这条链路一旦不通（中间证书没配全、principals 写错），排查必须回到源码与日志。

**[curl/curl](https://github.com/curl/curl)**（43349★，见仓库，C，2026-11-01，curl-8_23_0）是完整的 HTTP 栈：HTTP/1.1、HTTP/2、HTTP/3 over QUIC，外加证书链校验与 TLS 协商。它的协议源码是理解"客户端和服务器到底握了什么手"的第一站，和第二篇强相关。

**[git/git](https://github.com/git/git)**（64114★，见仓库，C，2026-11-02）需要知道它是 publish-only 镜像：改进通过 GitGitGadget 转成邮件列表补丁。你要能说清 `.git` 目录里 HEAD、index、reflog 各存什么，commit 与 checkout 分别改了谁——排障时"改错了回滚到哪"全靠这些概念。

### 三、把内核写小：两本教材、一个教学内核

**[mit-pdos/xv6-riscv](https://github.com/mit-pdos/xv6-riscv)**（10732★，见仓库，C，2026-10-26）是 MIT 6.004/6.1810 课程的教学内核，约千行 RISC-V 汇编加 C，实现了进程、调度、文件系统与并发原语。它和 Linux 内核的差别不是"简化版"，而是"砍掉一切非必需机制"：单核、轮转调度、没有虚拟内存。换来的是你能在一小时内读完整个系统并跑起来。

**[rustcc/writing-an-os-in-rust](https://github.com/rustcc/writing-an-os-in-rust)**（2264★，见仓库，Rust，2023-06-23）是国内流传最广的 OS 入门译本《使用 Rust 编写操作系统》，从裸机启动讲到分页、堆、文件系统与异步。它和 xv6 是同一条学习路径的两条腿：一条用 C 看经典设计，一条用 Rust 重新实现一遍。

**[aosabook/500lines](https://github.com/aosabook/500lines)**（29573★，见仓库，JavaScript，2023-08-19）每篇用 500 行以内的代码讲透一个系统级主题（DNS 解析器、Git 的对象模型、shell 解析器、负载均衡器），建立系统直觉的性价比最高。**[aosabook/aosabook](https://github.com/aosabook/aosabook)**（1449★，见仓库，HTML，2025-08-30）是《开源软件架构》四卷，PostgreSQL、Nginx、HBase、Tor 的作者级剖析，价值在"作者自己解释为什么这么设计"，面试与答辩能直接引用。

### 四、终端工作流：把摩擦磨掉

这一层不改系统行为，却决定你在赛场上每小时能压掉多少评分点。

编辑器用 **[neovim/neovim](https://github.com/neovim/neovim)**（103298★，见仓库，Vim Script，2026-11-02，v0.12.6）：它把 Vim 重构成可编程的编辑器，配置写 Lua、插件走 LSP，同时是运维速查表的载体。终端用 **[alacritty/alacritty](https://github.com/alacritty/alacritty)**（66105★，Apache-2.0，Rust，2026-10-26），OpenGL 加速、只做渲染不做多路复用，配合 tmux 才是完整方案。会话层是 **[tmux/tmux](https://github.com/tmux/tmux)**（50108★，ISC，C，2026-11-01，3.8），SSH 断线不掉会话、分屏切窗；**[starship/starship](https://github.com/starship/starship)**（60555★，ISC，Rust，2026-11-01，v1.27.0）用一行配置让 bash/zsh/fish 的提示符统一显示 git 分支与环境——多环境切换时它能帮你少点错机器。

检索三件套：**[junegunn/fzf](https://github.com/junegunn/fzf)**（83914★，MIT，Go，2026-10-29，v0.74.5）模糊查找，Ctrl-R 翻历史最省时间；**[sharkdp/fd](https://github.com/sharkdp/fd)**（44919★，Apache-2.0，Rust，2026-11-01，v10.5.0）替代 find；**[BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep)**（69626★，Unlicense，Rust，2026-10-27，15.2.0）是默认遵守 .gitignore 的递归正则搜索。版本控制用 **[jesseduffield/lazygit](https://github.com/jesseduffield/lazygit)**（83591★，MIT，Go，2026-10-31，v0.66.2），把冲突解决、暂存、回滚变成键盘点选，服务器上改配置时尤其好用。观测用 **[aristocratos/btop](https://github.com/aristocratos/btop)**（35211★，Apache-2.0，C++，2026-10-28，v1.4.8），终端里的图形化资源监视器。

Shell 这一支给的是不同选择：**[fish-shell/fish-shell](https://github.com/fish-shell/fish-shell)**（34389★，见仓库，Rust，2026-10-27，4.9.3）开箱即用的自动补全，适合新手与队友环境统一；**[zsh-users/zsh](https://github.com/zsh-users/zsh)**（4327★，见仓库，C，2026-11-01）是交互式玩法的上限；**[nushell/nushell](https://github.com/nushell/nushell)**（40761★，MIT，Rust，2026-11-01，0.116.1）把管道里的数据当表格，适合脚本化运维。历史与交互补两块：**[atuinsh/atuin](https://github.com/atuinsh/atuin)**（32173★，MIT，Rust，2026-11-02，v18.24.4）让 shell 历史可搜索可同步，替代原生 history，排障时的命令轨迹就是证据链；**[charmbracelet/gum](https://github.com/charmbracelet/gum)**（24553★，MIT，Go，2026-11-01，v2.0.2）给 Bash 脚本配上交互式选择框和密码输入。

### 五、值得精读的五个源码入口

读源码不是通读，是带着一个可验证的问题进去，翻到能回答它的函数为止。下面五个入口按投入产出比排序。

1. **调度器** — [torvalds/linux](https://github.com/torvalds/linux)：进内核目录找调度相关子目录，从实体结构里的 `vruntime` 字段读起，顺着权重表与时间片计算往下走，再看负载均衡如何在多核之间搬任务。问题是："两个进程一个 nice -5 一个 nice 0，CPU 份额差几倍？"产出物是一张权重与份额对照表，下面这段可以直接跑。
2. **服务管理** — [systemd/systemd](https://github.com/systemd/systemd)：从 core 目录里的 manager 与 unit 源码读起，看 unit 的加载、依赖解析与状态流转，再看日志部分怎么把 stdout 收进 journal。问题是："`systemctl start` 到服务真正 ready 之间发生了什么，中间哪一步失败会看到什么日志？"
3. **证书与密钥登录** — [openssh/openssh-portable](https://github.com/openssh/openssh-portable)：认证路径集中在服务端的 sshd-auth 与客户端的 sshconnect2 两组源码，从读密钥一路读到签名校验，再对照 ssh-keygen 签发 CA 与用户证书的流程。问题是："证书里的 principals、valid-after、valid-before 哪一个不匹配会报 Certificate invalid？"
4. **版本控制的内部结构** — [git/git](https://github.com/git/git)：从 index 相关源码读起，看暂存区为什么是第二个树对象，再看 refs 与 reflog 的写入时机。问题是："`git reset --soft` 与 `git reset --hard` 分别动了 index 里的什么、动了 refs 里的什么？"
5. **教学内核全链路** — [mit-pdos/xv6-riscv](https://github.com/mit-pdos/xv6-riscv)：kernel 目录里 proc 与 sched 两个文件就是全部：trap 处理、调度、上下文切换、fork 的页表复制。问题是："一个进程从用户态陷入内核再被调度出去，寄存器在哪几步被保存和恢复？"

想顺带看系统调用的教科书样例，就挑 [uutils/coreutils](https://github.com/uutils/coreutils) 里 ls 或 cp 的实现，问一句"报错信息是从哪一行抛出来的"。

调度器那段的核心公式不长，翻译成 Python 就能自己验证份额比例：

```python
"""CFS 虚拟运行时间（vruntime）的最小实现：把 kernel/sched/fair.c 的公式翻译成 Python。"""
NICE_TO_WEIGHT = {-20: 88761, -5: 3906, 0: 1024, 5: 335, 10: 110, 19: 15}


def vruntime(runtime_ns, weight, wsum):
    """vruntime += delta_exec * (base_weight / wsum)"""
    return runtime_ns * (weight / wsum)


WSUM = sum(NICE_TO_WEIGHT.values())
print(f"本示例的权重和 wsum = {WSUM}")
for nice, weight in sorted(NICE_TO_WEIGHT.items()):
    share = weight / WSUM * 100
    vr = vruntime(10_000_000, weight, WSUM)
    print(f"nice {nice:>3}  weight={weight:>6}  理想占比={share:6.3f}%  跑满 10ms 后 vruntime={vr:,.0f} ns")
print(f"nice -5 与 nice 0 的 CPU 份额比 = {NICE_TO_WEIGHT[-5] / NICE_TO_WEIGHT[0]:.2f} 倍")
```

```bash
set -euo pipefail

PID=$(pgrep -x systemd | head -n 1)
if [ -z "$PID" ]; then
  echo "no systemd process found"
  exit 0
fi
echo "== cmdline =="; tr '\0' ' ' < "/proc/$PID/cmdline"; echo
echo "== state =="; grep -E '^(State|Threads)' "/proc/$PID/status"
echo "== wchan =="; cat "/proc/$PID/wchan"; echo
echo "== cgroup =="; cat "/proc/$PID/cgroup"
echo "== cpus_allowed_list =="; grep -i cpus_allowed_list "/proc/$PID/status"
```

### 六、这几个仓库在世赛里怎么算分

Module A 的评分脚本只认功能验证：命令能跑、结果可查。所以下表说的是"哪个仓库对应哪一层能力"，而不是"背下仓库名就能加分"。

| 赛题考点 | 能力层 | 直接用得上的仓库 | 评分脚本会验证什么 | 加分方向 |
|---|---|---|---|---|
| A10 fstab 与备份脚本 | L1 系统层 | uutils/coreutils、fish/zsh/Nushell、systemd | 脚本可执行、产物落在指定目录、重启后挂载仍生效 | 用 systemd timer 代替 cron，并留下 journald 日志 |
| A11 SSH 证书 | L1 + PKI | openssh/openssh-portable、toybox/busybox | CA 签发成功、证书登录通过、非法证书被拒 | 说清证书扩展里的 principals 与有效期语义 |
| Module A 服务全栈（LDAP/Samba/DNS/CA/WireGuard/HAProxy） | L2/L3 | openssh、curl、git、uutils/coreutils | ldapsearch 查得到条目、Samba 共享可读写、证书链 verify OK | 把整套配置脚本化，一键重放而不是手敲 |
| Module D 故障排查 | L1 定位 | btop、tmux、atuin、lazygit、fd/ripgrep | 故障被复现、被定位、被修复 | 命令历史 + runbook 正是评分要的"过程发现" |
| Module C 容器与编排 | L1 内核视角 | systemd、torvalds/linux、uutils/coreutils | 容器内服务可用、资源限制生效 | 能讲清 cgroup 与 PID 1 在容器里的差异 |
| 限时效率层 | 不直接给分 | fzf、fd、ripgrep、atuin、lazygit、tmux、neovim | —— | 决定你在 4 小时里能做完并验证多少评分点 |

真正拉开分差的地方不在这儿。世赛按功能给分，代码漂亮不加分；拉开分差的是韩国锦标赛这类以 SLO 阶梯给分的赛制（异常处理 4 分 + 高可用 12 分 + 性能 12 分 + 成本 12 分），以及国赛的过程评分。同样一个功能，脚本化、可观测、节点数更少，就是下一档分数。工作流层的工具不产生分数，但决定你能不能在限时内做完并当场自证。

---

## 动手清单

1. [ ] 在一台 Rocky 9 或 Ubuntu 24.04 上用 `uname -r`、`ls /proc/1/ns`、`cat /proc/1/cgroup` 三条命令确认 PID 1 是谁，把结论写进一份 report.md。
2. [ ] 写一个循环打日志的 `/opt/demo/app.sh`，配一个 systemd unit（Restart=on-failure、After=network.target），用 `systemctl status` 与 `journalctl -u` 各截一份输出贴进报告。unit 参考：

```text
[Unit]
Description=Demo log writer
After=network.target

[Service]
Type=simple
ExecStart=/opt/demo/app.sh
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
```

```bash
set -euo pipefail

sudo systemctl daemon-reload
sudo systemctl enable --now demo.service
sudo systemctl is-active demo.service
sudo journalctl -u demo.service -n 20 --no-pager
```

3. [ ] 跑通上面那段 CFS 权重脚本，写出 nice -5 与 nice 0 的 CPU 份额差值，并解释 vruntime 的更新公式。
4. [ ] 用 fd + ripgrep + fzf 在 Linux 内核源码里定位调度相关函数，记录你敲的每条命令和命中结果：

```bash
set -euo pipefail

REPO=${1:-.}
echo "== fd 找文件 =="
fd -e c . "$REPO" | grep -i sched | head -n 10

echo "== ripgrep 找符号 =="
rg -n --type c 'vruntime' "$REPO" | head -n 20

echo "== fzf 交互挑选 =="
fd -e c . "$REPO" | fzf --query 'sched'
```

5. [ ] 编译并运行 xv6（QEMU），读 kernel 目录下的 sched 与 proc 两个文件，画出 trap → scheduler → context switch 的调用图。
6. [ ] 本地生成一个 CA、一个 user cert、一个 host cert，用 ssh 证书登录成功；再故意把 principals 写错，用 `ssh -vvv` 抓一次失败登录，并指出报错来自哪一段校验。
7. [ ] 在服务器上搭一遍 tmux + fzf + fd + ripgrep + atuin 的工作流：历史检索、文件模糊跳转、Git 变更点选各演示一次并截图。
8. [ ] 按 [云计算知识体系 · 11 竞赛实战指南](../knowledge/11-竞赛实战指南.md) 的失分点清单自查一次，把"证书链不完整""未使用资源没清理"这两类写进自己的 checklist。

---

## 自测

1. `systemctl start nginx` 后状态是 active，但 `ss -ltn` 里看不到 80 端口。给出三个不同层的原因，以及每个原因对应的验证命令。
2. 两个 CPU 密集进程，一个 nice -5 一个 nice 0，CPU 份额大约相差几倍？写出 vruntime 的更新公式，并说明权重从哪来。
3. 容器里 PID 1 是 shell 时，`docker stop` 之后为什么可能留下僵尸进程或孤儿？加上 `--init` 之后由谁接管？
4. xv6 与 Linux 内核在调度上的三处本质区别是什么？为什么 xv6 可以用轮转调度而 Linux 不用？
5. SSH 证书登录报 "Certificate invalid"，给出三种可能原因，并说明该去看服务端的哪份日志、需要打开哪个日志级别。
6. `git reset --soft`、`git reset --mixed`、`git reset --hard` 分别动了 index、refs、工作区里的哪些东西？
7. ripgrep 比 `grep -r` 快，而且命中的文件更少。少的那些是被什么过滤掉的？运维机上什么时候又必须绕开这层过滤？
8. Module A 的评分脚本只做功能验证，那"把运维动作脚本化"在分数上的实际收益是什么？收益主要出现在哪类赛制？

<details>
<summary>参考答案</summary>

1. 三层：(a) 进程起来即退出，Main PID 为空或反复重启 —— 用 `journalctl -u nginx -n 50` 看崩溃原因；(b) 进程活着但绑在别的地址或端口 —— 用 `ss -ltnp | grep nginx` 看实际监听地址，可能只绑了 127.0.0.1 或被 `listen` 指令改了端口；(c) 端口被占或被防火墙挡 —— 用 `ss -ltnp | grep :80` 看是否已有进程占用，用 `nft list ruleset`（或 `iptables -L -n`）确认放行规则；区分 (b)(c) 的关键是"同机 `curl -I http://127.0.0.1/` 是否通"。
2. 权重表（kernel/sched/core.c 的 prio_to_weight）：nice -5 是 3906，nice 0 是 1024，比值 3906/1024 ≈ 3.81 倍。公式是 `vruntime += delta_exec * (base_weight / wsum)`，wsum 是本机全部可运行任务的权重和；权重来自内核按 nice 值查表得到，不是线性映射。
3. PID 1 有特殊语义：内核会屏蔽那些它没有注册处理函数的信号，所以 `docker stop` 发出的 SIGTERM 对一个普通 shell 是"忽略"而不是"终止"；docker 等约 10 秒后补 SIGKILL，容器内被强杀的子进程变成僵尸，而 PID 1 若不回收就一直堆积。`--init` 会注入 tini 或 docker-init 作为 PID 1，由它转发信号并收养、回收僵尸进程。
4. 三处区别：xv6 是单核（不迁移、不做负载均衡）、轮转调度（没有优先级与 nice）、上下文切换保存全部寄存器且没有 CFS 的虚拟时间；Linux 是多核并行 + 负载均衡、用 vruntime 按权重分配 CPU 时间、支持抢占与多种调度类。根本原因是目标不同：xv6 为可读性牺牲一切非必需机制，Linux 要在多核异构负载下兼顾公平、吞吐与隔离。
5. 三种原因：(a) 客户端证书的 principals 里没有当前登录的用户名（签发时写错）；(b) 服务端信任的 CA 文件与服务端签发用的不是同一个 CA，或只放了叶子证书没放中间证书；(c) 证书有效期不覆盖当前时间（valid-before 已过期，或时钟偏移过大导致 valid-after 尚未生效）。看服务端 `/var/log/auth.log`（Debian/Ubuntu）或 `journalctl -u sshd`；Debian 默认不打印签名细节，需要把 `LogLevel` 调到 `DEBUG3` 才看得到是哪一项校验失败。
6. soft：只移动 HEAD（refs），index 与工作区都不动，改动重新回到暂存区；mixed：移动 HEAD 并重置 index 为 HEAD 对应的树，工作区不动，改动回到工作区且变成未暂存；hard：三者全动，工作区被 HEAD 的内容覆盖，未提交的改动丢失（已提交过才可能通过 reflog 找回）。
7. 少的那部分是 ripgrep 默认遵守 .gitignore、跳过隐藏文件、跳过二进制文件的结果；更快则来自并行遍历与不为每个文件启动一个 grep 进程。运维机上要找被忽略的目录（node_modules、构建产物、日志）或 .git 里被排除的路径时，必须绕开这层过滤，用 `grep -r --no-ignore` 或 `rg --no-ignore --hidden`。
8. 收益不在世赛的功能验证分，而在三类场景：一是韩国锦标赛这类按 SLO 阶梯给分的赛制，性能题要反复压测与回滚，脚本化直接压缩时间窗口，同样的稳定性就能压进更高一档；二是国赛的过程分与"操作留痕"要求；三是现场排障时减少手敲错误。评分层面脚本本身不加分，但"能当场重放一遍证明不是玄学"能支撑 Module D 的过程发现评分。

</details>

---

## 延伸资源

- [torvalds/linux](https://github.com/torvalds/linux) —— 内核行为的唯一权威源，答案在这里而不是在博客里
- [systemd/systemd](https://github.com/systemd/systemd) —— 开机之后机器干什么、依赖怎么解析、日志去哪了
- [uutils/coreutils](https://github.com/uutils/coreutils) —— 用最可读的代码看系统调用怎么用
- [mit-pdos/xv6-riscv](https://github.com/mit-pdos/xv6-riscv) —— 千行代码读完一个能跑的内核
- [rustcc/writing-an-os-in-rust](https://github.com/rustcc/writing-an-os-in-rust) —— 中文译本，从零写一个内核
- [aosabook/500lines](https://github.com/aosabook/500lines) —— 每篇 500 行讲透一个系统级主题
- [aosabook/aosabook](https://github.com/aosabook/aosabook) —— 作者自己解释设计取舍
- [openssh/openssh-portable](https://github.com/openssh/openssh-portable) —— SSH 证书登录的真实实现
- [git/git](https://github.com/git/git) —— index、refs、reflog 的权威出处
- [neovim/neovim](https://github.com/neovim/neovim) —— 可编程编辑器兼速查表载体
