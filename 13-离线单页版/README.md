# 13 · 离线单页版（原 cloud-computing-exam）

五个自包含 HTML，无外部 CSS / JS / 字体依赖。双击文件、手机浏览器、局域网静态服务都能直接打开，断网可用。

本目录由原独立仓库 [cloud-computing-exam](https://github.com/taimagongjie/cloud-computing-exam) 整体并入，保留了原提交历史（`e349ce6`）。并入后内部链接改为相对路径，不再依赖 htmlpreview。

## 页面

| 文件 | 内容 | 建议用时 |
|---|---|---|
| `start.html` | 总入口，按 1→4 顺序走 | — |
| `course.html` | 零基础通关课 · 13 课，含 25 词术语表，每课两道自测 | 2–3 天 |
| `simulator.html` | 离线仿真训练台 · 37 个判分点，四模块全流程 | 3–5 天 |
| `index.html` | 题库 · 125 题，14 个板块，选完即判分带解析 | 随时 |
| `lab.html` | 实操闯关清单 · 39 关，勾选进度存本机 | 真账号阶段 |

## 与 11-轻量刷题版的关系

同源。`11-轻量刷题版` 是后续扩展版：题库抽成 `bank.js` 单一数据源，增加冲刺仪表盘、闯关与仿真联动，页面也更长。

本目录保留最早的单页实现，价值在“小”和“能离线”：

- 每页一个文件，最大的 `course.html` 约 50 KB，弱网秒开；
- 无 `bank.js`、无构建、无外部请求，U 盘拷走就能用；
- 界面更简单，适合手机或低配机器。

需要完整功能（错题本、板块筛选、模拟考、仪表盘）时用 `11-轻量刷题版`；只需要“打开就能看、能做”时用本目录。

## 在线

- 总入口：<https://taimagongjie.github.io/cloud-computing-mastery/13-离线单页版/start.html>
- 题库：<https://taimagongjie.github.io/cloud-computing-mastery/13-离线单页版/index.html>

原仓库已并入本仓库，不再单独维护，建议在 GitHub 上归档（Archive）。
