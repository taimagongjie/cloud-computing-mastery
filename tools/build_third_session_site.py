#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 cloud3 在线备赛站（纸质文档风格，无卡片流/无渐变/无 emoji）。

源：02-全领域课程/09-竞赛专题/62–67 篇 Markdown
出：cloud3/*.html + assets/site.css + assets/site.js
用法：python tools/build_third_session_site.py
"""
import os
import re
import html
import urllib.parse

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "02-全领域课程", "09-竞赛专题")
OUT = os.path.join(ROOT, "cloud3")
GH = "https://github.com/taimagongjie/cloud-computing-mastery"

DOCS = [
    ("62_第三届省赛·AWS-GameDay技术文件深度解读.md", "01.html", "01",
     "技术工作文件解读", "赛制", "赛制、能力权重、面板分折算、样题逐条拆解"),
    ("63_第三届省赛·零基础12周训练计划.md", "02.html", "02",
     "零基础 12 周训练计划", "训练", "每周任务、验收标准与 30 天压缩版"),
    ("64_第三届省赛·6小时作战手册.md", "03.html", "03",
     "六小时作战手册", "临场", "8:30–14:30 分段时间盒、命令与取舍表"),
    ("65_第三届省赛·架构分40分自查表.md", "04.html", "04",
     "架构分 40 分自查表", "评分", "逐项拆解、裁判视角与可打印勾选版"),
    ("66_第三届省赛·故障排除演练库.md", "05.html", "05",
     "故障排除演练库", "排障", "20 个场景的现象、定位、根因与修复"),
    ("67_第三届省赛·样题复现与压测.md", "06.html", "06",
     "样题复现与压测", "实验", "本地复刻服务行为，再搬到 AWS 验证"),
]

CSS = r"""
:root{
  --paper:#fbf8f2; --paper-2:#f6f1e7; --ink:#211f1b; --ink-2:#5c574e;
  --ink-3:#8a8377; --rule:#e3ddcf; --rule-2:#cfc7b6; --wash:#f2ecdf;
  --red:#93382b; --blue:#2b5278; --code:#f5f0e5;
  --serif:"Source Han Serif SC","Noto Serif CJK SC","Songti SC",STSong,SimSun,serif;
  --sans:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Segoe UI",system-ui,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
  font:17px/1.95 var(--sans);letter-spacing:.012em;
  text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased}
a{color:var(--blue);text-decoration:none;border-bottom:1px solid rgba(43,82,120,.28)}
a:hover{border-bottom-color:var(--blue)}
:focus-visible{outline:2px solid var(--red);outline-offset:3px}
::selection{background:#eadfc9}

/* ---------- 页眉 ---------- */
.site-head{position:sticky;top:0;z-index:40;background:rgba(251,248,242,.96);
  border-bottom:1px solid var(--rule);backdrop-filter:saturate(120%) blur(4px)}
.head-in{max-width:1180px;margin:0 auto;padding:0 28px;height:58px;
  display:flex;align-items:center;gap:28px}
.wordmark{font-family:var(--serif);font-size:16px;color:var(--ink);border:0;letter-spacing:.06em;
  white-space:nowrap}
.wordmark span{color:var(--ink-3);font-size:13px;margin-left:10px;letter-spacing:.14em}
.chapters{display:flex;gap:2px;margin-left:auto;overflow-x:auto;scrollbar-width:none}
.chapters::-webkit-scrollbar{display:none}
.chapters a{border:0;color:var(--ink-2);font-size:13px;padding:6px 9px;white-space:nowrap;
  font-variant-numeric:tabular-nums}
.chapters a b{font:500 12px/1 var(--mono);color:var(--ink-3);margin-right:5px}
.chapters a:hover{color:var(--ink)}
.chapters a.on{color:var(--red)}
.chapters a.on b{color:var(--red)}
.tools{display:flex;align-items:center;gap:14px;white-space:nowrap}
.fs{display:flex;align-items:center;gap:2px;border-left:1px solid var(--rule);padding-left:14px}
.fs span{font-size:11px;color:var(--ink-3);letter-spacing:.12em;margin-right:4px}
.fs button{font:12px/1 var(--sans);color:var(--ink-3);background:none;border:1px solid transparent;
  padding:4px 6px;cursor:pointer;border-radius:2px}
.fs button:hover{color:var(--ink)}
.fs button.on{color:var(--red);border-color:var(--rule-2)}
.gh{font-size:12.5px;color:var(--ink-2);border:0;letter-spacing:.04em}

/* ---------- 进度 ---------- */
.rail{position:fixed;top:0;left:0;height:2px;width:0;background:var(--red);z-index:50;
  transition:width .08s linear}

/* ---------- 版心 ---------- */
.shell{max-width:1180px;margin:0 auto;padding:0 28px;
  display:grid;grid-template-columns:212px minmax(0,760px);gap:64px;justify-content:center}
.toc{position:sticky;top:58px;align-self:start;max-height:calc(100vh - 58px);
  overflow:auto;padding:44px 0 60px;font-size:13px;line-height:1.7}
.toc-h{font:500 11px/1 var(--mono);letter-spacing:.2em;color:var(--ink-3);margin:0 0 14px}
.toc ul{list-style:none;margin:0;padding:0}
.toc li{margin:0}
.toc a{display:block;border:0;color:var(--ink-2);padding:5px 0 5px 13px;
  border-left:2px solid transparent;line-height:1.55}
.toc a:hover{color:var(--ink)}
.toc a.on{color:var(--red);border-left-color:var(--red)}
.toc .s3 a{padding-left:25px;font-size:12.4px;color:var(--ink-3)}
.toc .s3 a.on{color:var(--red)}
.toc-m{display:none}

/* ---------- 文章 ---------- */
.article{padding:44px 0 96px;min-width:0}
.article-head{margin-bottom:34px}
.eyebrow{font:500 11.5px/1.4 var(--mono);letter-spacing:.22em;color:var(--ink-3);
  text-transform:uppercase;margin:0 0 14px}
.article h1{font-family:var(--serif);font-weight:700;font-size:36px;line-height:1.45;
  letter-spacing:.01em;margin:0 0 14px;color:var(--ink)}
.deck{font-size:16px;color:var(--ink-2);margin:0 0 18px;line-height:1.8}
.meta{font-size:12.5px;color:var(--ink-3);letter-spacing:.04em;margin:0;
  padding-top:16px;border-top:1px solid var(--rule)}
.meta i{font-style:normal;margin:0 8px;color:var(--rule-2)}

.prose{font-size:17px;line-height:1.95}
.prose > h1:first-child{display:none}
.prose h2{font-family:var(--serif);font-size:25px;font-weight:700;line-height:1.5;
  margin:2.5em 0 .7em;padding-top:.9em;border-top:1px solid var(--rule);
  scroll-margin-top:76px;letter-spacing:.01em}
.prose h3{font-size:17.5px;font-weight:700;margin:2em 0 .55em;line-height:1.6;
  scroll-margin-top:76px}
.prose h4{font-size:15.5px;font-weight:700;margin:1.6em 0 .4em;color:var(--ink-2)}
.prose p{margin:.85em 0}
.prose ul,.prose ol{padding-left:1.5em;margin:.8em 0}
.prose li{margin:.32em 0}
.prose strong{font-weight:700}
.prose em{font-style:normal;color:var(--ink-2)}
.prose hr{border:0;border-top:1px solid var(--rule);margin:2.4em 0}

.prose blockquote{margin:1.5em 0;padding:2px 0 2px 20px;border-left:2px solid var(--rule-2);
  color:var(--ink-2);font-size:15.5px;line-height:1.9}
.prose blockquote p{margin:.35em 0}
.prose blockquote.warn{border-left-color:var(--red)}
.prose blockquote.warn strong:first-child{color:var(--red)}

.prose code{font:13px/1.6 var(--mono);background:var(--wash);padding:1px 5px;
  border-radius:2px;color:#4a4237}
.prose pre{background:var(--code);border:1px solid var(--rule);border-radius:3px;
  padding:18px 20px;overflow:auto;margin:1.4em 0;line-height:1.75}
.prose pre code{background:none;border:0;padding:0;font-size:12.7px;color:#332f28}

.table-wrap{margin:1.5em 0;overflow-x:auto;scrollbar-width:thin;scrollbar-color:var(--rule-2) transparent}
@media (min-width:1200px){.prose .table-wrap{margin-right:-170px}}
.table-wrap::-webkit-scrollbar{height:6px}
.table-wrap::-webkit-scrollbar-thumb{background:var(--rule-2);border-radius:0}
.prose table{border-collapse:collapse;width:100%;font-size:13.6px;line-height:1.7}
.prose thead th{text-align:left;font-weight:700;padding:8px 12px 8px 0;
  border-top:1.5px solid var(--ink);border-bottom:1px solid var(--ink);vertical-align:bottom;
  white-space:nowrap}
.prose tbody td{padding:9px 12px 9px 0;border-bottom:1px solid var(--rule);vertical-align:top;
  overflow-wrap:break-word}
.prose tbody td:first-child{white-space:nowrap;color:var(--ink-3);font-family:var(--mono);font-size:12.4px}
.prose td code,.prose th code{white-space:normal;word-break:break-all}
.prose tbody tr:last-child td{border-bottom:1px solid var(--rule-2)}

.prose li.task{list-style:none;margin-left:-1.3em;padding-left:1.75em;position:relative}
.prose li.task .cb{position:absolute;left:0;top:.52em;width:13px;height:13px;
  border:1px solid var(--ink-3);border-radius:2px}
.prose li.task.done .cb{background:var(--ink);border-color:var(--ink)}
.prose li.task.done .cb::after{content:"";position:absolute;left:3.5px;top:1px;width:3px;height:7px;
  border:solid var(--paper);border-width:0 1.5px 1.5px 0;transform:rotate(45deg)}

.pager{display:flex;justify-content:space-between;gap:20px;margin-top:72px;
  padding-top:20px;border-top:1px solid var(--rule);font-size:14px}
.pager a{border:0;color:var(--ink-2);max-width:48%}
.pager a:hover{color:var(--red)}
.pager small{display:block;font:11px/1 var(--mono);letter-spacing:.16em;color:var(--ink-3);margin-bottom:6px}
.pager .next{text-align:right;margin-left:auto}

/* ---------- 首页（封面 + 目录） ---------- */
.cover{max-width:760px;margin:0 auto;padding:84px 28px 0}
.cover .kicker{font:500 11.5px/1.4 var(--mono);letter-spacing:.24em;color:var(--ink-3);
  margin:0 0 22px}
.cover h1{font-family:var(--serif);font-size:44px;line-height:1.4;font-weight:700;
  margin:0 0 18px;letter-spacing:.01em}
.cover .lead{font-size:16.5px;line-height:1.95;color:var(--ink-2);margin:0 0 26px;max-width:640px}
.cover .meta{margin-bottom:34px}
.start{display:flex;gap:22px;align-items:center;flex-wrap:wrap;margin:0 0 8px}
.start .primary{display:inline-block;background:var(--ink);color:var(--paper);
  padding:11px 20px;border:0;font-size:14.5px;letter-spacing:.03em}
.start .primary:hover{background:var(--red)}
.start .secondary{border-bottom:1px solid var(--rule-2);font-size:13.5px;color:var(--ink-2);
  padding-bottom:2px}
.start .secondary:hover{color:var(--ink);border-bottom-color:var(--ink)}

.facts{max-width:760px;margin:56px auto 0;padding:0 28px}
.facts table{border-collapse:collapse;width:100%;font-size:14.5px}
.facts th{width:88px;text-align:left;font-weight:500;color:var(--ink-3);padding:11px 20px 11px 0;
  border-top:1px solid var(--rule);vertical-align:top;font-size:13px;letter-spacing:.08em;
  white-space:nowrap}
.facts td{padding:11px 0;border-top:1px solid var(--rule);color:var(--ink-2)}
.facts tr:last-child th,.facts tr:last-child td{border-bottom:1px solid var(--rule)}
.facts b{color:var(--ink);font-weight:700}

.index{max-width:760px;margin:0 auto;padding:0 28px}
.sec-h{display:flex;align-items:baseline;gap:14px;margin:64px 0 6px}
.sec-h h2{font-family:var(--serif);font-size:21px;font-weight:700;margin:0}
.sec-h span{font:11px/1 var(--mono);letter-spacing:.18em;color:var(--ink-3)}
.sec-note{color:var(--ink-3);font-size:13px;margin:6px 0 18px}

.list{margin:0;padding:0;list-style:none;border-top:1px solid var(--rule-2)}
.list li{border-bottom:1px solid var(--rule)}
.list a{display:grid;grid-template-columns:44px 1fr auto;gap:4px 14px;align-items:baseline;
  padding:18px 2px;border:0;color:var(--ink)}
.list a:hover{background:rgba(242,236,223,.55)}
.list .no{font:13px/1.6 var(--mono);color:var(--ink-3);letter-spacing:.04em}
.list a:hover .no{color:var(--red)}
.list .t{font-size:16.5px;font-weight:600}
.list .d{grid-column:2;color:var(--ink-2);font-size:13.5px;line-height:1.7}
.list .m{font:11.5px/1.6 var(--mono);color:var(--ink-3);letter-spacing:.06em;text-align:right}

.lab-table{width:100%;border-collapse:collapse;font-size:14px;margin:4px 0 0}
.lab-table td{padding:10px 0;border-bottom:1px solid var(--rule);color:var(--ink-2)}
.lab-table td:first-child{width:44%;font:12.5px/1.6 var(--mono);color:var(--ink)}
.lab-table tr:last-child td{border-bottom:1px solid var(--rule-2)}

.note-box{margin:44px 0 0;padding:16px 20px;background:var(--paper-2);
  border:1px solid var(--rule);font-size:13.5px;line-height:1.85;color:var(--ink-2)}
.note-box b{color:var(--ink)}
.wrap-foot{max-width:760px;margin:0 auto;padding:0 28px}
.site-foot{border-top:1px solid var(--rule);margin-top:72px;padding:26px 0 60px;
  font-size:12.5px;color:var(--ink-3);display:flex;gap:18px;flex-wrap:wrap;
  justify-content:space-between;max-width:1180px;margin-left:auto;margin-right:auto;padding-left:28px;
  padding-right:28px}
.site-foot a{border:0;color:var(--ink-2)}

/* ---------- 字号 ---------- */
html[data-fs="s"] .prose{font-size:16px;line-height:1.9}
html[data-fs="l"] .prose{font-size:18.5px;line-height:2.05}
html[data-fs="l"] .article h1{font-size:38px}
html[data-fs="s"] .article h1{font-size:34px}

/* ---------- 响应式 ---------- */
@media (max-width:940px){
  .head-in{padding:0 18px;gap:14px}
  .wordmark span{display:none}
  .chapters{order:3;width:100%;margin:0;padding:0 0 6px}
  .head-in{height:auto;flex-wrap:wrap;padding-top:12px;padding-bottom:0}
  .tools{margin-left:auto}
  .shell{display:block;padding:0 20px}
  .toc{display:none}
  .toc-m{display:block;margin:26px 0 0;border:1px solid var(--rule);
    background:var(--paper-2);padding:10px 14px;font-size:13px}
  .toc-m summary{cursor:pointer;color:var(--ink-2);letter-spacing:.06em}
  .toc-m ul{list-style:none;margin:10px 0 2px;padding:0;columns:2;column-gap:18px}
  .toc-m li{margin:0 0 4px;break-inside:avoid}
  .toc-m a{border:0;color:var(--ink-2);display:block;font-size:12.5px;line-height:1.6}
  .article{padding-top:30px}
  .article h1{font-size:27px}
  .prose{font-size:16.5px}
  .prose h2{font-size:21px}
  .cover{padding-top:52px}
  .cover h1{font-size:32px}
  .list a{grid-template-columns:36px 1fr}
  .list .m{grid-column:2;text-align:left}
  .facts th{width:74px}
  .site-foot{padding-left:20px;padding-right:20px}
}
@media (max-width:520px){
  .cover h1{font-size:28px}
  .cover{padding-top:42px}
  .facts,.index,.cover{padding-left:18px;padding-right:18px}
  .prose{font-size:16px}
  .prose table{font-size:13.5px}
  .prose pre{padding:14px}
}

@media print{
  .site-head,.toc,.toc-m,.rail,.pager,.start,.site-foot{display:none!important}
  body{background:#fff;font-size:10.5pt}
  .shell{display:block;max-width:none;padding:0}
  .article{padding:0}
  a{color:#000;border:0}
  .prose h2{page-break-after:avoid}
  .prose table,.prose pre{page-break-inside:avoid}
}
"""

JS = r"""
/* 阅读进度 + 目录高亮 + 字号 */
(function(){
  var rail=document.querySelector('.rail');
  function onScroll(){
    if(!rail)return;
    var h=document.documentElement;
    var max=h.scrollHeight-h.clientHeight;
    rail.style.width=(max>0?(h.scrollTop/max*100):0)+'%';
  }
  addEventListener('scroll',onScroll,{passive:true});onScroll();

  var links=[].slice.call(document.querySelectorAll('.toc a'));
  var heads=links.map(function(a){var id=a.getAttribute('href').slice(1);
    return document.getElementById(id);}).filter(Boolean);
  if(heads.length&&'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){
        if(!e.isIntersecting)return;
        links.forEach(function(l){l.classList.remove('on')});
        var a=links.find(function(l){return l.getAttribute('href')==='#'+e.target.id});
        if(a)a.classList.add('on');
      });
    },{rootMargin:'-12% 0px -76% 0px'});
    heads.forEach(function(h){io.observe(h)});
  }

  var root=document.documentElement, btns=[].slice.call(document.querySelectorAll('.fs button'));
  try{var saved=localStorage.getItem('cloud3-fs'); if(saved)root.setAttribute('data-fs',saved);}catch(e){}
  btns.forEach(function(b){
    var cur=root.getAttribute('data-fs')||'m';
    b.classList.toggle('on',b.dataset.fs===cur);
    b.addEventListener('click',function(){
      root.setAttribute('data-fs',b.dataset.fs);
      try{localStorage.setItem('cloud3-fs',b.dataset.fs)}catch(e){}
      btns.forEach(function(x){x.classList.toggle('on',x===b)});
    });
  });
})();
"""

EMOJI = re.compile(
    "[" "\U0001F300-\U0001FAFF" "\U00002600-\U000027BF" "\U0001F000-\U0001F0FF"
    "\U00002B00-\U00002BFF" "\U0000FE0F" "\U0000200D" "]+"
)


def clean_emoji(s):
    return EMOJI.sub("", s).replace("  ", " ")


def rewrite_links(md_text):
    mapping = {d[0]: d[1] for d in DOCS}

    def repl(m):
        label, target = m.group(1), m.group(2)
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return m.group(0)
        path, _, anchor = target.partition("#")
        base = os.path.basename(path)
        if base in mapping and "/" not in path:
            clean = re.sub(r"\.md$", "", label)
            return f"[{clean}]({mapping[base]}{'#' + anchor if anchor else ''})"
        resolved = os.path.normpath(os.path.join(SRC, path))
        rel = os.path.relpath(resolved, ROOT).replace("\\", "/")
        kind = "tree" if os.path.isdir(resolved) else "blob"
        url = f"{GH}/{kind}/main/{urllib.parse.quote(rel)}"
        return f"[{label}]({url})"

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl, md_text)


def postprocess(body):
    body = re.sub(r"<blockquote>(\s*<p>)(?:🛑|⚠️|✅|💡|📌)\s*",
                  r'<blockquote class="warn">\1', body)
    body = body.replace("<blockquote>", '<blockquote class="note">')
    body = re.sub(r"<blockquote class=\"note\">(\s*<p>)(?:🛑|⚠️|✅|💡|📌)\s*",
                  r'<blockquote class="note warn">\1', body)
    body = clean_emoji(body)
    body = re.sub(r"<li>\[([ xX])\]\s*",
                  lambda m: '<li class="task%s"><span class="cb"></span>' % (" done" if m.group(1).lower() == "x" else ""),
                  body)

    def wrap_table(m):
        inner = m.group(1)
        cols = inner.count("<th ") + inner.count("<th>")
        style = f' style="min-width:{cols * 120}px"' if cols >= 5 else ""
        return f'<div class="table-wrap"><table{style}>{inner}</table></div>'

    body = re.sub(r"<table>(.*?)</table>", wrap_table, body, flags=re.S)
    return body


def toc_html(tokens):
    out = ["<ul>"]
    flat = []

    def walk(items, level=2):
        for t in items:
            if t["level"] < 2:
                if t.get("children"):
                    walk(t["children"], 2)
                continue
            cls = "s3" if t["level"] == 3 else "s2"
            out.append(f'<li class="{cls}"><a href="#{t["id"]}">{html.escape(t["name"])}</a></li>')
            flat.append((t["id"], t["name"], t["level"]))
            if t.get("children"):
                walk(t["children"], t["level"] + 1)

    walk(tokens)
    out.append("</ul>")
    return "".join(out), flat


DOC_TMPL = """<!DOCTYPE html>
<html lang="zh-CN" data-fs="m"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 云计算项目备赛资料</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/site.css">
</head><body>
<div class="rail" id="rail"></div>
<header class="site-head"><div class="head-in">
  <a class="wordmark" href="./">云计算项目备赛资料<span>第三届山东省职业技能大赛</span></a>
  <nav class="chapters">{nav}</nav>
  <div class="tools">
    <div class="fs"><span>字号</span>
      <button data-fs="s" title="小号字">小</button>
      <button data-fs="m" title="中号字">中</button>
      <button data-fs="l" title="大号字">大</button>
    </div>
    <a class="gh" href="{gh}" target="_blank" rel="noopener">GitHub</a>
  </div>
</div></header>

<div class="shell">
  <aside class="toc"><p class="toc-h">目录</p>{toc}</aside>
  <main class="article">
    <details class="toc-m"><summary>本页目录</summary>{toc}</details>
    <header class="article-head">
      <p class="eyebrow">第 {num} 篇 · {kind}</p>
      <h1>{title}</h1>
      <p class="deck">{desc}</p>
      <p class="meta">依据《第三届山东省职业技能大赛云计算项目技术工作文件》<i>·</i>阅读约 {mins} 分钟</p>
    </header>
    <div class="prose">{body}</div>
    <nav class="pager">{prev}{next}</nav>
  </main>
</div>

<footer class="site-foot">
  <span>学习整理，非官方材料；评分细则以赛场裁判表为准。</span>
  <span><a href="./">总目录</a> · <a href="{gh}" target="_blank" rel="noopener">GitHub 仓库</a></span>
</footer>
<script src="assets/site.js"></script>
</body></html>
"""

INDEX = """<!DOCTYPE html>
<html lang="zh-CN" data-fs="m"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>云计算项目备赛资料 · 第三届山东省职业技能大赛</title>
<meta name="description" content="依据第三届山东省职业技能大赛云计算项目技术工作文件整理的备赛资料：赛制解读、12 周训练计划、六小时作战手册、架构分自查、故障演练与样题复现。">
<link rel="stylesheet" href="assets/site.css">
</head><body>
<div class="rail" id="rail"></div>
<header class="site-head"><div class="head-in">
  <a class="wordmark" href="./">云计算项目备赛资料<span>第三届山东省职业技能大赛</span></a>
  <nav class="chapters">{nav}</nav>
  <div class="tools">
    <div class="fs"><span>字号</span>
      <button data-fs="s" title="小号字">小</button>
      <button data-fs="m" title="中号字">中</button>
      <button data-fs="l" title="大号字">大</button>
    </div>
    <a class="gh" href="{gh}" target="_blank" rel="noopener">GitHub</a>
  </div>
</div></header>

<section class="cover">
  <p class="kicker">第三届山东省职业技能大赛 · 云计算项目</p>
  <h1>备赛资料</h1>
  <p class="lead">依据《第三届山东省职业技能大赛云计算项目技术工作文件》（2026 年 12 月）整理。赛制与评分构成、训练计划、临场手册、评分自查、故障演练和样题复现，共六部分。</p>
  <p class="meta">6 篇<i>·</i>约 4.2 万字<i>·</i>2026 年 12 月 17 日更新<i>·</i>在线阅读，无需下载</p>
  <div class="start">
    <a class="primary" href="01.html">从赛制解读开始</a>
    <a class="secondary" href="{pdf}" target="_blank" rel="noopener">查看官方技术文件（PDF）</a>
  </div>
</section>

<section class="facts">
  <table>
    <tr><th>竞赛形式</th><td><b>单人赛</b>，1 人 1 工位，共 16 个工位</td></tr>
    <tr><th>比赛时长</th><td><b>6 小时</b>（8:30–14:30，午餐 11:40–12:10 计入赛时）</td></tr>
    <tr><th>评分构成</th><td>面板分 <b>60</b>（GameDay 平台自动）＋架构分 <b>40</b>（裁判评分）</td></tr>
    <tr><th>技术栈</th><td>VPC / EC2 / ELB / Auto Scaling / RDS(MySQL) / EFS</td></tr>
  </table>
</section>

<section class="index">
  <div class="sec-h"><h2>目录</h2><span>CONTENTS</span></div>
  <ol class="list">
    {items}
  </ol>

  <div class="sec-h"><h2>配套实验室</h2><span>LAB</span></div>
  <p class="sec-note">代码在仓库中，可下载运行；文档页内已给出每个脚本的用途与执行顺序。</p>
  <table class="lab-table">
    <tr><td>server.py</td><td>复刻 5 并发、排队、503、MySQL 缓存与 EFS 日志</td></tr>
    <tr><td>loadtest.py</td><td>并发压测，统计 200/503 与 P50/P95/P99</td></tr>
    <tr><td>vpc-create.sh</td><td>创建 VPC、4 个子网、IGW、NAT 与 4 个安全组</td></tr>
    <tr><td>score-check.sh</td><td>用 AWS CLI 检查架构分可机检项</td></tr>
    <tr><td>user-data.sh</td><td>EC2 初始化：挂载 EFS、配置服务、开机自启</td></tr>
  </table>
  <p style="margin:16px 0 0"><a href="{lab}" target="_blank" rel="noopener">实验室目录（GitHub）</a></p>

  <div class="note-box">
    <b>阅读说明</b><br>
    本站为备赛学习整理，不是官方发布；评分细则、赛场规则与技术细节以官方技术工作文件和裁判现场评分为准。
    文中标注的 40 分拆解为依据官方样表复原的训练用表，完整评分表赛前密封。
  </div>
</section>

<footer class="site-foot">
  <span>依据官方技术工作文件整理 · 更新于 2026-12-17</span>
  <span><a href="{gh}" target="_blank" rel="noopener">GitHub 仓库</a> · <a href="{pdf}" target="_blank" rel="noopener">官方 PDF</a></span>
</footer>
<script src="assets/site.js"></script>
</body></html>
"""


def nav_html(active=None):
    short = {"01": "解读", "02": "计划", "03": "手册",
             "04": "自查", "05": "排障", "06": "样题"}
    out = []
    for d in DOCS:
        cls = ' class="on"' if d[1] == active else ""
        out.append(f'<a{cls} href="{d[1]}"><b>{d[2]}</b>{short[d[2]]}</a>')
    return "".join(out)


def main():
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with open(os.path.join(OUT, "assets", "site.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    with open(os.path.join(OUT, "assets", "site.js"), "w", encoding="utf-8") as f:
        f.write(JS)

    items = []
    total_chars = 0
    pages = []
    for idx, (fname, out_html, num, title, kind, desc) in enumerate(DOCS):
        path = os.path.join(SRC, fname)
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        total_chars += len(raw)
        body_md = re.sub(r"\A#\s+.+\n", "", raw)
        body = markdown.Markdown(
            extensions=["tables", "fenced_code", "toc", "sane_lists"],
            extension_configs={"toc": {"permalink": False}},
        ).convert(rewrite_links(body_md))
        body = postprocess(body)

        md_for_toc = markdown.Markdown(extensions=["toc"])
        md_for_toc.convert(rewrite_links(body_md))
        toc, _ = toc_html(md_for_toc.toc_tokens)

        mins = max(1, round(len(raw) / 450))
        prev_link = next_link = ""
        if idx > 0:
            p = DOCS[idx - 1]
            prev_link = f'<a href="{p[1]}"><small>上一篇</small>{p[3]}</a>'
        if idx < len(DOCS) - 1:
            n = DOCS[idx + 1]
            next_link = f'<a class="next" href="{n[1]}"><small>下一篇</small>{n[3]}</a>'

        page = DOC_TMPL.format(
            title=title, desc=desc, nav=nav_html(out_html), toc=toc, body=body,
            mins=mins, prev=prev_link, next=next_link, num=num, kind=kind, gh=GH,
        )
        with open(os.path.join(OUT, out_html), "w", encoding="utf-8") as f:
            f.write(page)
        pages.append(out_html)
        items.append(
            f'<li><a href="{out_html}"><span class="no">{num}</span>'
            f'<span class="t">{title}</span><span class="m">{mins} 分钟</span>'
            f'<span class="d">{desc}</span></a></li>'
        )

    index = INDEX.format(
        nav=nav_html(),
        items="\n    ".join(items),
        gh=GH,
        lab=f"{GH}/tree/main/" + urllib.parse.quote("03-实战实验室/第三届省赛样题"),
        pdf=f"{GH}/blob/main/" + urllib.parse.quote(
            "05-题库与模拟考/公开赛题归档/02_山东省赛/第三届山东省职业技能大赛_云计算项目技术工作文件.pdf"),
    )
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    print("built", len(pages), "docs,", total_chars, "chars")


if __name__ == "__main__":
    main()
