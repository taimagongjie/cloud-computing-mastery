#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 09-竞赛专题 里第三届省赛的 6 篇 Markdown 生成可在线学习的静态站点。

输出：仓库根目录 cloud3/（GitHub Pages 直接可访问）
用法：python tools/build_third_session_site.py
依赖：markdown（pip install markdown）
"""
import os
import re
import html
import urllib.parse
from datetime import date

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "02-全领域课程", "09-竞赛专题")
OUT = os.path.join(ROOT, "cloud3")
GH = "https://github.com/taimagongjie/cloud-computing-mastery"

DOCS = [
    ("62_第三届省赛·AWS-GameDay技术文件深度解读.md", "01.html", "01", "技术文件解读", "赛制 · 权重 · 评分数学 · 样题拆解"),
    ("63_第三届省赛·零基础12周训练计划.md", "02.html", "02", "零基础 12 周计划", "每周任务 · 验收标准 · 30 天压缩版"),
    ("64_第三届省赛·6小时作战手册.md", "03.html", "03", "6 小时作战手册", "分段时间盒 · 命令 · 取舍表"),
    ("65_第三届省赛·架构分40分自查表.md", "04.html", "04", "架构分 40 分自查", "逐项拆解 · 裁判视角 · 勾选版"),
    ("66_第三届省赛·故障排除演练库.md", "05.html", "05", "故障排除演练库", "20 个场景 · 5 分钟定位"),
    ("67_第三届省赛·样题复现与压测.md", "06.html", "06", "样题复现与压测", "本地复刻 · AWS 部署 · 压测"),
]

CSS = r"""
:root{
  --bg:#0f1115; --panel:#151922; --panel2:#1b202b; --line:#2a2f3a;
  --text:#e9e6df; --muted:#98a0ad; --amber:#e8a33d; --teal:#4fb0a5; --red:#e06c6c;
  --code:#0b0d12;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);
  font:16px/1.85 "PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif;
  -webkit-font-smoothing:antialiased}
a{color:var(--teal);text-decoration:none}
a:hover{text-decoration:underline}
.topbar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:18px;
  padding:10px 20px;background:rgba(15,17,21,.92);backdrop-filter:blur(8px);
  border-bottom:1px solid var(--line);flex-wrap:wrap}
.brand{font-weight:700;color:var(--text);font-size:15px}
.brand span{color:var(--amber)}
.topnav{display:flex;gap:6px;flex-wrap:nowrap;overflow-x:auto;max-width:100%;margin-left:auto;
  scrollbar-width:none;-webkit-overflow-scrolling:touch}
.topnav::-webkit-scrollbar{display:none}
.topnav a{white-space:nowrap;flex:0 0 auto}
.topnav a{font-size:13px;color:var(--muted);padding:4px 10px;border-radius:99px;border:1px solid transparent}
.topnav a:hover{color:var(--text);border-color:var(--line);text-decoration:none}
.topnav a.on{color:var(--amber);border-color:rgba(232,163,61,.4);background:rgba(232,163,61,.08)}
.progress{position:fixed;top:0;left:0;height:2px;width:0;background:var(--amber);z-index:60;transition:width .1s}
.layout{display:grid;grid-template-columns:260px minmax(0,860px);gap:44px;
  max-width:1220px;margin:0 auto;padding:34px 22px 90px;justify-content:center}
.toc{position:sticky;top:70px;align-self:start;max-height:calc(100vh - 100px);overflow:auto;
  font-size:13.5px;border-left:1px solid var(--line);padding-left:16px}
.toc b{display:block;color:var(--muted);font-weight:600;font-size:12px;letter-spacing:.08em;margin-bottom:10px}
.toc ul{list-style:none;margin:0;padding:0}
.toc li{margin:2px 0}
.toc a{color:var(--muted);display:block;padding:3px 0;line-height:1.5}
.toc a:hover{color:var(--text);text-decoration:none}
.toc a.active{color:var(--amber)}
.toc .lvl3{padding-left:12px;font-size:12.5px}
.doc{min-width:0}
.crumb{font-size:12px;color:var(--muted);letter-spacing:.06em;margin-bottom:8px}
.crumb b{color:var(--amber);font-weight:600}
.doc h1{font-size:30px;line-height:1.35;margin:.2em 0 .5em;font-weight:750;letter-spacing:.01em}
.doc h2{font-size:21px;margin:2.2em 0 .7em;padding-bottom:.35em;border-bottom:1px solid var(--line);
  color:#fff;scroll-margin-top:80px}
.doc h3{font-size:17px;margin:1.8em 0 .5em;color:var(--amber);scroll-margin-top:80px}
.doc h4{font-size:15px;margin:1.4em 0 .4em;color:var(--text)}
.doc p{margin:.75em 0}
.doc ul,.doc ol{padding-left:1.35em;margin:.7em 0}
.doc li{margin:.3em 0}
.doc li.task{list-style:none;margin-left:-1.1em;padding-left:1.5em;position:relative}
.doc li.task .cb{position:absolute;left:0;top:.42em;width:13px;height:13px;border:1.5px solid var(--muted);
  border-radius:3px;display:inline-block}
.doc li.task.done .cb{background:var(--teal);border-color:var(--teal)}
.doc li.task.done .cb::after{content:"";position:absolute;left:3px;top:0;width:4px;height:8px;
  border:solid #0f1115;border-width:0 2px 2px 0;transform:rotate(45deg)}
.doc blockquote{margin:1.1em 0;padding:12px 16px;background:var(--panel);border-left:3px solid var(--amber);
  border-radius:0 8px 8px 0;color:#cfd3da}
.doc blockquote p{margin:.25em 0}
.doc code{background:var(--code);border:1px solid var(--line);border-radius:4px;padding:1px 5px;
  font:13px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace;color:#f0c987}
.doc pre{background:var(--code);border:1px solid var(--line);border-radius:10px;padding:16px 18px;
  overflow:auto;margin:1.1em 0;line-height:1.6}
.doc pre code{background:none;border:0;padding:0;color:#dfe3ea;font-size:13px}
.doc table{width:100%;border-collapse:collapse;margin:1.2em 0;font-size:14px;display:block;overflow-x:auto}
.doc thead th{background:var(--panel2);color:#fff;text-align:left;font-weight:600}
.doc th,.doc td{border:1px solid var(--line);padding:8px 10px;vertical-align:top}
.doc tbody tr:nth-child(even){background:rgba(255,255,255,.015)}
.doc hr{border:0;border-top:1px solid var(--line);margin:2.2em 0}
.doc strong{color:#fff}
.pager{display:flex;justify-content:space-between;gap:12px;margin-top:56px;padding-top:22px;
  border-top:1px solid var(--line);font-size:14px}
.pager a{display:block;max-width:48%;color:var(--muted)}
.pager a:hover{color:var(--text);text-decoration:none}
.pager small{display:block;font-size:11px;letter-spacing:.08em;color:#6d7480}
.pager .next{text-align:right;margin-left:auto}
footer{max-width:1220px;margin:0 auto;padding:26px 22px 50px;color:var(--muted);font-size:13px;
  border-top:1px solid var(--line)}
footer a{color:var(--teal)}
/* 首页 */
.hero{max-width:1000px;margin:0 auto;padding:56px 22px 10px}
.hero .kicker{color:var(--amber);font-size:13px;letter-spacing:.14em;text-transform:uppercase}
.hero h1{font-size:40px;line-height:1.25;margin:.25em 0 .3em;letter-spacing:.01em}
.hero p{color:var(--muted);font-size:16px;max-width:720px;margin:.4em 0}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;
  max-width:1000px;margin:26px auto 0;padding:0 22px}
.fact{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.fact b{display:block;font-size:22px;color:var(--amber);line-height:1.2}
.fact span{font-size:12.5px;color:var(--muted)}
.section{max-width:1000px;margin:0 auto;padding:38px 22px 0}
.section h2{font-size:20px;margin:0 0 14px;color:#fff}
.section .sub{color:var(--muted);font-size:14px;margin:-8px 0 16px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
a.card{display:block;background:var(--panel);border:1px solid var(--line);border-radius:14px;
  padding:18px 18px 16px;color:var(--text);transition:.16s;position:relative}
a.card:hover{border-color:var(--amber);transform:translateY(-2px);text-decoration:none}
a.card .num{font:600 12px/1 ui-monospace,Consolas,monospace;color:var(--amber);letter-spacing:.1em}
a.card b{display:block;font-size:16px;margin:8px 0 4px}
a.card em{font-style:normal;color:var(--muted);font-size:13px;display:block;line-height:1.6}
a.card .arrow{position:absolute;right:16px;top:16px;color:var(--muted)}
.path{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:0;margin:8px 0 0;
  border:1px solid var(--line);border-radius:12px;overflow:hidden}
.path div{background:var(--panel);padding:14px 16px;border-right:1px solid var(--line)}
.path div:last-child{border-right:0}
.path b{display:block;color:var(--teal);font-size:13px;margin-bottom:4px}
.path span{font-size:12.5px;color:var(--muted);line-height:1.5}
.lab{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin-top:6px}
.lab code{background:var(--code);border:1px solid var(--line);border-radius:4px;padding:1px 5px;font-size:13px}
.lab ul{margin:.4em 0 0;padding-left:1.2em}
.lab li{font-size:13.5px;color:#cfd3da;margin:.25em 0}
.cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 0}
.cta a{display:inline-block;padding:10px 18px;border-radius:10px;font-size:14px;font-weight:600}
.cta .primary{background:var(--amber);color:#151922}
.cta .ghost{border:1px solid var(--line);color:var(--text)}
.cta a:hover{text-decoration:none;filter:brightness(1.05)}
@media (max-width:900px){
  .layout{grid-template-columns:1fr;gap:20px;padding-top:20px}
  .toc{position:static;max-height:none;border-left:0;border-top:1px solid var(--line);
    padding:12px 0 0;order:-1;overflow:hidden}
  .toc ul{display:flex;flex-wrap:nowrap;overflow-x:auto;gap:6px;padding:0 0 6px;
    scrollbar-width:none;-webkit-overflow-scrolling:touch}
  .toc ul::-webkit-scrollbar{display:none}
  .toc li{background:var(--panel);border:1px solid var(--line);border-radius:99px;
    padding:2px 10px;white-space:nowrap;flex:0 0 auto}
  .toc .lvl3{display:none}
  .hero h1{font-size:30px}
  .doc h1{font-size:24px}
}
"""

JS = r"""
const prog=document.getElementById('prog');
if(prog){addEventListener('scroll',()=>{const h=document.documentElement;
  const p=h.scrollTop/(h.scrollHeight-h.clientHeight||1);prog.style.width=(p*100)+'%';},{passive:true});}
const links=[...document.querySelectorAll('.toc a')];
const heads=links.map(a=>document.querySelector(a.getAttribute('href'))).filter(Boolean);
if(heads.length){const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){
  links.forEach(l=>l.classList.remove('active'));
  const a=links.find(l=>l.getAttribute('href')==='#'+e.target.id); if(a)a.classList.add('active');}});},
  {rootMargin:'-15% 0px -75% 0px'});heads.forEach(h=>io.observe(h));}
"""

DOC_TMPL = """<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 第三届省赛备赛站</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/site.css">
</head><body>
<div class="progress" id="prog"></div>
<header class="topbar">
  <a class="brand" href="./">☁️ 第三届省赛 <span>· 备赛站</span></a>
  <nav class="topnav">{nav}<a href="{gh}" target="_blank" rel="noopener">GitHub ↗</a></nav>
</header>
<main class="layout">
  <aside class="toc"><b>本页目录</b>{toc}</aside>
  <article class="doc">
    <div class="crumb">第三届省赛 / <b>{num}</b> · 阅读约 {mins} 分钟</div>
    {body}
    <div class="pager">{prev}{next}</div>
  </article>
</main>
<footer>
  <a href="./">← 返回备赛站首页</a> ·
  <a href="{gh}" target="_blank" rel="noopener">仓库源码</a> ·
  依据《第三届山东省职业技能大赛 云计算项目技术工作文件》(2026-12)
  <script src="assets/site.js"></script>
</footer>
</body></html>
"""

INDEX = """<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>第三届省赛 · AWS GameDay 备赛站</title>
<meta name="description" content="第三届山东省职业技能大赛云计算项目备赛站：赛制解读、12 周计划、6 小时作战手册、架构分自查、故障库、样题实验室。">
<link rel="stylesheet" href="assets/site.css">
</head><body>
<header class="topbar">
  <a class="brand" href="./">☁️ 第三届省赛 <span>· 备赛站</span></a>
  <nav class="topnav">
    <a class="on" href="./">总览</a>
    <a href="01.html">解读</a><a href="02.html">计划</a><a href="03.html">手册</a>
    <a href="04.html">自查</a><a href="05.html">排障</a><a href="06.html">样题</a>
    <a href="{gh}" target="_blank" rel="noopener">GitHub ↗</a>
  </nav>
</header>

<section class="hero">
  <div class="kicker">山东省职业技能大赛 · 云计算项目 · 第三届</div>
  <h1>6 小时，一个人，<br>把一套 AWS 架构从 0 搭到能评分</h1>
  <p>官方技术文件已确认：<b>GameDay 平台实操，面板分 60 + 架构分 40</b>。这里把赛制、训练路线、当天 SOP、40 分自查、20 个故障场景和可运行的样题实验室，全部整理成可以在线直接学的页面。</p>
  <div class="cta">
    <a class="primary" href="02.html">从 12 周计划开始 →</a>
    <a class="ghost" href="01.html">先看赛制解读</a>
    <a class="ghost" href="03.html">比赛当天怎么打</a>
  </div>
</section>

<div class="facts">
  <div class="fact"><b>6 h</b><span>8:30–14:30，午餐计入</span></div>
  <div class="fact"><b>60 + 40</b><span>面板分 + 架构分</span></div>
  <div class="fact"><b>1 人</b><span>单人赛，16 个工位</span></div>
  <div class="fact"><b>5 并发</b><span>Server 上限，超了 503</span></div>
  <div class="fact"><b>2 AZ</b><span>VPC / ASG / RDS 都要跨</span></div>
</div>

<section class="section">
  <h2>六个模块，按顺序学</h2>
  <p class="sub">每个页面都能直接看，不需要下载；代码在仓库里，点 GitHub 链接即可。</p>
  <div class="cards">
    <a class="card" href="01.html"><span class="num">01</span><span class="arrow">↗</span><b>技术文件解读</b><em>赛制事实卡、7 项能力权重、面板分折算数学、样题逐句拆解、与旧判断的冲突。</em></a>
    <a class="card" href="02.html"><span class="num">02</span><span class="arrow">↗</span><b>零基础 12 周计划</b><em>每周一个核心服务 + 一个架构模式 + 一个故障场景，带验收标准和 30 天压缩版。</em></a>
    <a class="card" href="03.html"><span class="num">03</span><span class="arrow">↗</span><b>6 小时作战手册</b><em>8:30–14:30 分段时间盒、每段命令、时间不够时的取舍表、三条红线。</em></a>
    <a class="card" href="04.html"><span class="num">04</span><span class="arrow">↗</span><b>架构分 40 分自查</b><em>按官方样表复原的 40 分拆解，逐项「裁判看什么/怎么做/怎么验证」。</em></a>
    <a class="card" href="05.html"><span class="num">05</span><span class="arrow">↗</span><b>故障排除演练库</b><em>20 个场景：现象 → 定位命令 → 根因 → 修复，目标 5 分钟定位。</em></a>
    <a class="card" href="06.html"><span class="num">06</span><span class="arrow">↗</span><b>样题复现与压测</b><em>本地复刻 5 并发/503/MySQL 缓存/EFS 日志，再搬到 AWS 验证。</em></a>
  </div>
</section>

<section class="section">
  <h2>一条主线：先能跑，再能扛，最后能讲</h2>
  <div class="path">
    <div><b>第 1 阶段 · 地基</b><span>Linux 30 命令 / CIDR / SSH / systemd</span></div>
    <div><b>第 2 阶段 · 核心</b><span>IAM / VPC / EC2 / S3 / CLI</span></div>
    <div><b>第 3 阶段 · 高可用</b><span>ALB / ASG / RDS / EFS 双 AZ</span></div>
    <div><b>第 4 阶段 · 排障</b><span>20 个场景盲排，5 分钟定位</span></div>
    <div><b>第 5 阶段 · 冲刺</b><span>3 次全真模拟 + 40 分自查</span></div>
  </div>
</section>

<section class="section">
  <h2>配套实验室（代码在仓库，可直接跑）</h2>
  <div class="lab">
    <ul>
      <li><code>server.py</code> — 复刻 5 并发 / 队列 / 503 / MySQL 缓存 / EFS 日志</li>
      <li><code>loadtest.py</code> — 并发压测，统计 200/503 与 P50/P95/P99</li>
      <li><code>vpc-create.sh</code> — 一键建 VPC / 4 子网 / IGW / NAT / 4 安全组</li>
      <li><code>score-check.sh</code> — 用 AWS CLI 自查架构分（只读）</li>
      <li><code>user-data.sh</code> · <code>cloudserver.service</code> — 启动模板与开机自启</li>
    </ul>
    <div class="cta">
      <a class="ghost" href="{lab}" target="_blank" rel="noopener">打开实验室目录 ↗</a>
      <a class="ghost" href="{pdf}" target="_blank" rel="noopener">官方技术文件 PDF ↗</a>
    </div>
  </div>
</section>

<footer>
  第三届山东省职业技能大赛 · 云计算项目 · 备赛站 ·
  <a href="{gh}" target="_blank" rel="noopener">GitHub 仓库</a> ·
  内容依据官方技术工作文件（2026-12），训练站点非官方。
</footer>
</body></html>
"""


def rewrite_links(md_text):
    """把 .md 相对链接改写成站内 html 或 GitHub 链接。"""
    mapping = {d[0]: d[1] for d in DOCS}

    def repl(m):
        label, target = m.group(1), m.group(2)
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return m.group(0)
        path, _, anchor = target.partition("#")
        base = os.path.basename(path)
        if base in mapping and "/" not in path:
            return f"[{label}]({mapping[base]}{'#' + anchor if anchor else ''})"
        # 其余指向仓库文件：转成 GitHub 链接
        resolved = os.path.normpath(os.path.join(SRC, path))
        rel = os.path.relpath(resolved, ROOT).replace("\\", "/")
        kind = "tree" if os.path.isdir(resolved) else "blob"
        url = f"{GH}/{kind}/main/{urllib.parse.quote(rel)}"
        return f"[{label}]({url})"

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl, md_text)


def task_lists(html_text):
    def repl(m):
        done = m.group(1).lower() == "x"
        return f'<li class="task{" done" if done else ""}"><span class="cb"></span>'
    return re.sub(r"<li>\[([ xX])\]\s*", repl, html_text)


def build_toc(tokens):
    if not tokens:
        return ""
    out = ["<ul>"]

    def walk(items):
        for t in items:
            lvl = t["level"]
            if lvl in (2, 3):
                cls = "lvl3" if lvl == 3 else "lvl2"
                out.append(f'<li class="{cls}"><a href="#{t["id"]}">{html.escape(t["name"])}</a></li>')
            if t.get("children"):
                walk(t["children"])

    walk(tokens)
    out.append("</ul>")
    return "".join(out)


def main():
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with open(os.path.join(OUT, "assets", "site.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    with open(os.path.join(OUT, "assets", "site.js"), "w", encoding="utf-8") as f:
        f.write(JS)

    nav_all = "".join(
        f'<a href="{d[1]}">{d[2]} {d[3]}</a>' for d in DOCS
    )
    pages = []
    for idx, (fname, out_html, num, title, desc) in enumerate(DOCS):
        path = os.path.join(SRC, fname)
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        text = rewrite_links(raw)
        md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                               extension_configs={"toc": {"permalink": False}})
        body = md.convert(text)
        body = task_lists(body)
        mins = max(1, round(len(raw) / 450))
        prev_link = next_link = ""
        if idx > 0:
            p = DOCS[idx - 1]
            prev_link = f'<a href="{p[1]}"><small>← 上一篇</small>{p[3]}</a>'
        if idx < len(DOCS) - 1:
            n = DOCS[idx + 1]
            next_link = f'<a class="next" href="{n[1]}"><small>下一篇 →</small>{n[3]}</a>'
        page = DOC_TMPL.format(
            title=title, desc=desc, nav=nav_all, toc=build_toc(md.toc_tokens),
            body=body, mins=mins, prev=prev_link, next=next_link, num=num, gh=GH,
        )
        with open(os.path.join(OUT, out_html), "w", encoding="utf-8") as f:
            f.write(page)
        pages.append((out_html, title))

    index = INDEX.format(
        gh=GH,
        lab=f"{GH}/tree/main/" + urllib.parse.quote("03-实战实验室/第三届省赛样题"),
        pdf=f"{GH}/blob/main/" + urllib.parse.quote("05-题库与模拟考/公开赛题归档/02_山东省赛/第三届山东省职业技能大赛_云计算项目技术工作文件.pdf"),
    )
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    print(f"built {len(pages)} doc pages + index -> {OUT}")


if __name__ == "__main__":
    main()
