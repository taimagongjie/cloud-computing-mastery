#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cloud3 站点生成器 · 工程档案风格（纸 / 墨 双主题）

- 源：02-全领域课程/09-竞赛专题/62–67 篇 Markdown
- 出：cloud3/*.html + assets/site.css + assets/site.js
- 用法：python tools/build_third_session_site.py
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
  --bg:#f5f1e7; --bg-2:#eee8da; --bg-3:#e8e1d1;
  --ink:#1a1815; --ink-2:#565045; --ink-3:#8a8172;
  --line:#dcd3c1; --line-2:#b5aa94;
  --accent:#8c3a2a; --accent-wash:rgba(140,58,42,.07);
  --link:#244f6c; --code:#efe9da;
  --serif:"Source Han Serif SC","Noto Serif CJK SC","Songti SC",STSong,SimSun,serif;
  --sans:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Segoe UI",system-ui,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;
  color-scheme:light;
}
html[data-theme="ink"]{
  --bg:#141311; --bg-2:#1b1917; --bg-3:#211e1a;
  --ink:#e6dfd2; --ink-2:#a29a8c; --ink-3:#736b5f;
  --line:#2b2823; --line-2:#433d34;
  --accent:#cf7359; --accent-wash:rgba(207,115,89,.10);
  --link:#8fb3c7; --code:#1a1815;
  color-scheme:dark;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font:17.5px/1.95 var(--sans);letter-spacing:.012em;
  text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased;
  transition:background .18s ease,color .18s ease}
a{color:var(--link);text-decoration:none;border-bottom:1px solid color-mix(in srgb,var(--link) 30%,transparent)}
a:hover{border-bottom-color:var(--link)}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
::selection{background:color-mix(in srgb,var(--accent) 18%,transparent)}

/* ---------- 页眉 ---------- */
.site-head{position:sticky;top:0;z-index:40;background:color-mix(in srgb,var(--bg) 94%,transparent);
  border-bottom:1px solid var(--line);backdrop-filter:blur(6px) saturate(120%)}
.head-in{max-width:1200px;margin:0 auto;padding:0 30px;height:60px;
  display:flex;align-items:center;gap:24px}
.brand{display:flex;align-items:baseline;gap:12px;border:0;color:var(--ink);white-space:nowrap}
.brand b{font-family:var(--serif);font-size:16px;font-weight:700;letter-spacing:.05em}
.brand span{font:10.5px/1 var(--mono);letter-spacing:.16em;color:var(--ink-3)}
.chapters{display:flex;gap:0;margin-left:auto;overflow-x:auto;scrollbar-width:none;min-width:0}
.chapters::-webkit-scrollbar{display:none}
.chapters a{border:0;color:var(--ink-2);font-size:13px;padding:6px 11px;white-space:nowrap;
  position:relative;letter-spacing:.02em}
.chapters a b{font:500 11px/1 var(--mono);color:var(--ink-3);margin-right:6px}
.chapters a:hover{color:var(--ink)}
.chapters a.on{color:var(--accent)}
.chapters a.on b{color:var(--accent)}
.chapters a.on::after{content:"";position:absolute;left:11px;right:11px;bottom:0;height:1px;
  background:var(--accent)}
.tools{display:flex;align-items:center;gap:12px;white-space:nowrap;flex:0 0 auto}
.fs{display:flex;align-items:center;gap:1px;border-left:1px solid var(--line);padding-left:12px}
.fs button,.theme button{font:12px/1 var(--sans);color:var(--ink-3);background:none;
  border:1px solid transparent;padding:4px 6px;cursor:pointer;border-radius:2px}
.fs button:hover,.theme button:hover{color:var(--ink)}
.fs button.on{color:var(--accent);border-color:var(--line-2)}
.theme{display:flex;gap:1px;border-left:1px solid var(--line);padding-left:12px}
.theme button.on{color:var(--accent);border-color:var(--line-2)}
.gh{font:11.5px/1 var(--mono);color:var(--ink-2);border:0;letter-spacing:.06em}

/* ---------- 进度 ---------- */
.rail{position:fixed;top:0;left:0;height:2px;width:0;background:var(--accent);z-index:50;
  transition:width .08s linear}

/* ---------- 版心 ---------- */
.shell{max-width:1200px;margin:0 auto;padding:0 30px;
  display:grid;grid-template-columns:236px minmax(0,700px);gap:64px;justify-content:center}
.toc{position:sticky;top:60px;align-self:start;max-height:calc(100vh - 60px);
  overflow:auto;padding:46px 0 60px;font-size:13px;line-height:1.62}
.toc-h{font:500 10.5px/1 var(--mono);letter-spacing:.2em;color:var(--ink-3);margin:0 0 16px}
.toc ul{list-style:none;margin:0;padding:0}
.toc li{margin:0}
.toc a{display:block;border:0;color:var(--ink-2);padding:5px 0 5px 14px;
  border-left:1px solid var(--line);line-height:1.6}
.toc a:hover{color:var(--ink);border-left-color:var(--ink-3)}
.toc a.on{color:var(--accent);border-left:1px solid var(--accent)}
.toc .s3{display:none}
.toc-m{display:none}

/* ---------- 文章 ---------- */
.article{padding:46px 0 100px;min-width:0}
.doc-id{font:500 10.5px/1.4 var(--mono);letter-spacing:.18em;color:var(--ink-3);margin:0 0 18px}
.doc-id b{color:var(--accent);font-weight:500}
.article h1{font-family:var(--serif);font-weight:700;font-size:37px;line-height:1.42;
  letter-spacing:.008em;margin:0 0 16px;color:var(--ink)}
.deck{font-size:16px;color:var(--ink-2);margin:0 0 18px;line-height:1.8}
.byline{font-size:12.3px;color:var(--ink-3);letter-spacing:.03em;margin:0;
  padding:14px 0 16px;border-top:1px solid var(--line-2);border-bottom:1px solid var(--line)}
.byline i{font-style:normal;margin:0 9px;color:var(--line-2)}

.prose{font-size:17.5px;line-height:1.95;margin-top:36px}
.prose > h1:first-child{display:none}
.prose h2{font-family:var(--serif);font-size:25px;font-weight:700;line-height:1.5;
  margin:2.6em 0 .75em;padding-top:1em;border-top:1px solid var(--line);
  scroll-margin-top:78px;letter-spacing:.01em}
.prose h3{font-size:17.5px;font-weight:700;margin:2.1em 0 .55em;line-height:1.6;
  scroll-margin-top:78px}
.prose h4{font-size:15.5px;font-weight:700;margin:1.7em 0 .4em;color:var(--ink-2)}
.prose p{margin:.88em 0}
.prose ul,.prose ol{padding-left:1.55em;margin:.85em 0}
.prose li{margin:.34em 0}
.prose li::marker{color:var(--ink-3)}
.prose strong{font-weight:700;color:var(--ink)}
.prose em{font-style:normal;color:var(--ink-2)}
.prose hr{border:0;border-top:1px solid var(--line);margin:2.5em 0}
.prose hr + h2{border-top:0;padding-top:0;margin-top:1.9em}

.prose blockquote{margin:1.6em 0;padding:4px 0 4px 20px;border-left:2px solid var(--line-2);
  color:var(--ink-2);font-size:15.5px;line-height:1.92}
.prose blockquote p{margin:.38em 0}
.prose blockquote.warn{border-left-color:var(--accent);background:var(--accent-wash);
  padding:12px 16px 12px 18px}

.prose code{font:13px/1.6 var(--mono);background:var(--bg-2);padding:1px 5px;
  border-radius:2px;color:var(--ink)}
.prose pre{background:var(--code);border:1px solid var(--line);border-radius:3px;
  padding:18px 20px;overflow:auto;margin:1.5em 0;line-height:1.75}
.prose pre code{background:none;border:0;padding:0;font-size:12.8px;color:var(--ink)}

.table-wrap{margin:1.6em 0;overflow-x:auto;scrollbar-width:thin;
  scrollbar-color:var(--line-2) transparent}
@media (min-width:1200px){.prose .table-wrap{margin-right:-176px}}
.table-wrap::-webkit-scrollbar{height:6px}
.table-wrap::-webkit-scrollbar-thumb{background:var(--line-2);border-radius:0}
.prose table{border-collapse:collapse;width:100%;font-size:13.6px;line-height:1.7}
.prose thead th{text-align:left;font-weight:700;padding:8px 12px 8px 0;
  border-top:1.5px solid var(--ink);border-bottom:1px solid var(--ink);
  vertical-align:bottom;white-space:nowrap}
.prose tbody td{padding:9px 12px 9px 0;border-bottom:1px solid var(--line);
  vertical-align:top;overflow-wrap:break-word}
.prose tbody td:first-child{white-space:nowrap;color:var(--ink-3);font-family:var(--mono);
  font-size:12.4px}
.prose td code,.prose th code{white-space:normal;word-break:break-all}

.prose li.task{list-style:none;margin-left:-1.3em;padding-left:1.75em;position:relative}
.prose li.task .cb{position:absolute;left:0;top:.52em;width:13px;height:13px;
  border:1px solid var(--ink-3);border-radius:2px}
.prose li.task.done .cb{background:var(--ink);border-color:var(--ink)}
.prose li.task.done .cb::after{content:"";position:absolute;left:3.5px;top:1px;width:3px;height:7px;
  border:solid var(--bg);border-width:0 1.5px 1.5px 0;transform:rotate(45deg)}

.pager{display:flex;justify-content:space-between;gap:20px;margin-top:76px;
  padding-top:20px;border-top:1px solid var(--line-2);font-size:14px}
.pager a{border:0;color:var(--ink-2);max-width:48%}
.pager a:hover{color:var(--accent)}
.pager small{display:block;font:10.5px/1 var(--mono);letter-spacing:.18em;color:var(--ink-3);
  margin-bottom:7px}
.pager .next{text-align:right;margin-left:auto}

/* ---------- 首页 ---------- */
.cover{max-width:760px;margin:0 auto;padding:78px 30px 0}
.cover .doc-id{margin-bottom:22px}
.cover h1{font-family:var(--serif);font-size:46px;line-height:1.36;font-weight:700;
  margin:0 0 18px;letter-spacing:.008em}
.cover .lead{font-size:16.5px;line-height:1.98;color:var(--ink-2);margin:0 0 24px;max-width:648px}
.cover .byline{margin-bottom:34px}
.start{display:flex;gap:24px;align-items:center;flex-wrap:wrap}
.start .primary{display:inline-block;background:var(--ink);color:var(--bg);
  padding:11px 22px;border:0;font-size:14.5px;letter-spacing:.04em;border-radius:1px}
.start .primary:hover{background:var(--accent)}
.start .secondary{border-bottom:1px solid var(--line-2);font-size:13.5px;color:var(--ink-2);
  padding-bottom:2px}
.start .secondary:hover{color:var(--ink);border-bottom-color:var(--ink)}

.facts{max-width:760px;margin:60px auto 0;padding:0 30px}
.facts table{border-collapse:collapse;width:100%;font-size:14.5px}
.facts th{width:86px;text-align:left;font-weight:500;color:var(--ink-3);padding:11px 22px 11px 0;
  border-top:1px solid var(--line);vertical-align:top;font-size:12.5px;letter-spacing:.1em;
  white-space:nowrap;font-family:var(--mono)}
.facts td{padding:11px 0;border-top:1px solid var(--line);color:var(--ink-2)}
.facts tr:last-child th,.facts tr:last-child td{border-bottom:1px solid var(--line)}
.facts b{color:var(--ink);font-weight:700}

.index{max-width:760px;margin:0 auto;padding:0 30px}
.sec-h{display:flex;align-items:baseline;gap:14px;margin:66px 0 8px}
.sec-h h2{font-family:var(--serif);font-size:21px;font-weight:700;margin:0}
.sec-h span{font:10.5px/1 var(--mono);letter-spacing:.2em;color:var(--ink-3)}
.sec-note{color:var(--ink-3);font-size:13px;margin:8px 0 18px}

.list{margin:0;padding:0;list-style:none;border-top:1px solid var(--line-2)}
.list li{border-bottom:1px solid var(--line)}
.list a{display:grid;grid-template-columns:46px 1fr auto;gap:3px 16px;align-items:baseline;
  padding:18px 2px;border:0;color:var(--ink);transition:background .12s ease}
.list a:hover{background:var(--bg-2)}
.list .no{font:12.5px/1.6 var(--mono);color:var(--ink-3);letter-spacing:.04em}
.list a:hover .no{color:var(--accent)}
.list .t{font-size:16.5px;font-weight:600}
.list .d{grid-column:2;color:var(--ink-2);font-size:13.5px;line-height:1.7}
.list .m{font:11px/1.6 var(--mono);color:var(--ink-3);letter-spacing:.06em;text-align:right}
.list a::after{content:"→";grid-column:3;color:var(--accent);font-size:13px;opacity:0;
  transition:opacity .12s ease;align-self:center}
.list a:hover::after{opacity:1}

.lab-table{width:100%;border-collapse:collapse;font-size:14px;margin:4px 0 0}
.lab-table td{padding:10px 0;border-bottom:1px solid var(--line);color:var(--ink-2)}
.lab-table td:first-child{width:44%;font:12.4px/1.6 var(--mono);color:var(--ink)}
.lab-table tr:last-child td{border-bottom:1px solid var(--line-2)}

.note-box{margin:46px 0 0;padding:18px 22px;background:var(--bg-2);
  border:1px solid var(--line);font-size:13.5px;line-height:1.88;color:var(--ink-2)}
.note-box b{color:var(--ink)}

/* ---------- 赛程刻度 ---------- */
.ruler{margin:18px 0 0;padding:18px 0 6px;border-top:1px solid var(--line);
  border-bottom:1px solid var(--line);overflow-x:auto}
.ruler svg{display:block;width:100%;min-width:640px;height:auto}
.ruler-cap{display:flex;justify-content:space-between;gap:16px;margin:10px 0 0;
  font-size:12px;color:var(--ink-3);flex-wrap:wrap}
.ruler-cap a{border:0;color:var(--ink-2)}

.wrap-foot{max-width:760px;margin:0 auto;padding:0 30px}
.site-foot{border-top:1px solid var(--line);margin-top:76px;padding:26px 0 64px;
  font-size:12.2px;color:var(--ink-3);display:flex;gap:18px;flex-wrap:wrap;
  justify-content:space-between;max-width:1200px;margin-left:auto;margin-right:auto;
  padding-left:30px;padding-right:30px}
.site-foot a{border:0;color:var(--ink-2)}

/* ---------- 字号 ---------- */
html[data-fs="s"] .prose{font-size:16.2px;line-height:1.9}
html[data-fs="l"] .prose{font-size:19px;line-height:2.02}

@media (max-width:960px){
  .head-in{padding:10px 18px 0;height:auto;flex-wrap:wrap;gap:10px}
  .brand span{display:none}
  .chapters{order:3;width:100%;margin:0;padding-bottom:6px;justify-content:flex-start}
  .chapters a{font-size:0;padding:8px 14px}
  .chapters a b{font-size:12px;margin:0}
  .chapters a.on::after{left:14px;right:14px}
  .tools{margin-left:auto}
  .shell{display:block;padding:0 20px}
  .toc{display:none}
  .toc-m{display:block;margin:24px 0 0;border:1px solid var(--line);background:var(--bg-2);
    padding:10px 14px;font-size:13px}
  .toc-m summary{cursor:pointer;color:var(--ink-2);letter-spacing:.06em}
  .toc-m ul{list-style:none;margin:10px 0 2px;padding:0;columns:2;column-gap:18px}
  .toc-m li{margin:0 0 4px;break-inside:avoid}
  .toc-m a{border:0;color:var(--ink-2);display:block;font-size:12.4px;line-height:1.6}
  .article{padding-top:30px}
  .article h1{font-size:27px}
  .prose{font-size:16.5px;margin-top:28px}
  .prose h2{font-size:21px}
  .cover{padding-top:48px}
  .cover h1{font-size:33px}
  .list a{grid-template-columns:36px 1fr}
  .list .m{grid-column:2;text-align:left}
  .list a::after{display:none}
  .facts th{width:78px}
}
@media (max-width:520px){
  .cover h1{font-size:28px}
  .cover{padding-top:38px}
  .facts,.index,.cover{padding-left:18px;padding-right:18px}
  .prose{font-size:16px}
  .prose table{font-size:13.2px}
  .prose pre{padding:14px}
  .site-foot{padding-left:18px;padding-right:18px}
}
@media (prefers-reduced-motion:reduce){
  *{transition:none!important;scroll-behavior:auto!important}
}
@media print{
  :root{--bg:#fff;--bg-2:#fff;--ink:#000;--ink-2:#333;--ink-3:#666;--line:#bbb;--line-2:#888}
  .site-head,.toc,.toc-m,.rail,.pager,.start,.site-foot,.ruler-cap{display:none!important}
  body{background:#fff;font-size:10.5pt}
  .shell{display:block;max-width:none;padding:0}
  .article{padding:0}
  .byline{box-shadow:none}
  a{color:#000;border:0}
  .prose h2{page-break-after:avoid}
  .prose table,.prose pre{page-break-inside:avoid}
}
"""

JS = r"""
(function(){
  var root=document.documentElement;

  /* 主题：纸 / 墨 */
  var tBtns=[].slice.call(document.querySelectorAll('.theme button'));
  function applyTheme(t){
    root.setAttribute('data-theme',t);
    tBtns.forEach(function(b){b.classList.toggle('on',b.dataset.theme===t);
      b.setAttribute('aria-pressed',b.dataset.theme===t?'true':'false');});
    try{localStorage.setItem('cloud3-theme',t)}catch(e){}
  }
  var savedTheme=null;
  try{savedTheme=localStorage.getItem('cloud3-theme')}catch(e){}
  var qp=null;
  try{qp=new URLSearchParams(location.search).get('theme')}catch(e){}
  applyTheme(qp||savedTheme||'paper');
  tBtns.forEach(function(b){b.addEventListener('click',function(){applyTheme(b.dataset.theme)})});

  /* 字号 */
  var fBtns=[].slice.call(document.querySelectorAll('.fs button'));
  try{var f=localStorage.getItem('cloud3-fs');if(f)root.setAttribute('data-fs',f);}catch(e){}
  fBtns.forEach(function(b){
    b.classList.toggle('on',b.dataset.fs===(root.getAttribute('data-fs')||'m'));
    b.addEventListener('click',function(){
      root.setAttribute('data-fs',b.dataset.fs);
      try{localStorage.setItem('cloud3-fs',b.dataset.fs)}catch(e){}
      fBtns.forEach(function(x){x.classList.toggle('on',x===b)});
    });
  });

  /* 进度线 */
  var rail=document.querySelector('.rail');
  function onScroll(){
    if(!rail)return;
    var h=document.documentElement,max=h.scrollHeight-h.clientHeight;
    rail.style.width=(max>0?(h.scrollTop/max*100):0)+'%';
  }
  addEventListener('scroll',onScroll,{passive:true});onScroll();

  /* 目录高亮 */
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  var heads=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))}).filter(Boolean);
  if(heads.length&&'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){
        if(!e.isIntersecting)return;
        links.forEach(function(l){l.classList.remove('on')});
        var a=links.find(function(l){return l.getAttribute('href')==='#'+e.target.id});
        if(a)a.classList.add('on');
      });
    },{rootMargin:'-10% 0px -78% 0px'});
    heads.forEach(function(h){io.observe(h)});
  }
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
    doc_map = {"62_": "01.html", "63_": "02.html", "64_": "03.html",
               "65_": "04.html", "66_": "05.html", "67_": "06.html"}

    def link_codes(m):
        text = m.group(1)
        for k, v in doc_map.items():
            if text.startswith(k):
                label = re.sub(r"\.md$", "", text)
                return f'<a href="{v}"><code>{label}</code></a>'
        return m.group(0)

    body = re.sub(r"<code>([^<]*?\.md)</code>", link_codes, body)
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

    return re.sub(r"<table>(.*?)</table>", wrap_table, body, flags=re.S)


def toc_html(tokens):
    out = ["<ul>"]

    def short(name):
        return re.sub(r"[（(][^）)]*[）)]\s*$", "", name).strip()

    def walk(items):
        for t in items:
            if t["level"] < 2:
                walk(t.get("children", []))
                continue
            cls = "s3" if t["level"] == 3 else "s2"
            out.append(f'<li class="{cls}"><a href="#{t["id"]}">{html.escape(short(t["name"]))}</a></li>')
            walk(t.get("children", []))

    walk(tokens)
    out.append("</ul>")
    return "".join(out)


def ruler_svg():
    """6 小时赛程刻度：08:30 → 14:30，按手册的训练时间分配。"""
    segs = [
        ("08:30", "读题", 10), ("08:40", "网络", 50), ("09:30", "计算与数据", 70),
        ("10:40", "负载", 40), ("11:20", "EFS", 20), ("11:40", "午餐", 30),
        ("12:10", "弹性", 60), ("13:10", "排障", 40), ("13:50", "补分", 25),
        ("14:15", "交卷", 15),
    ]
    total = sum(s[2] for s in segs)
    W, H = 700.0, 104.0
    x, y, h = 6.0, 40.0, 18.0
    parts = [f'<svg viewBox="0 0 {int(W)} {int(H)}" role="img" aria-label="六小时赛程分配">']
    parts.append(f'<rect x="{x}" y="{y}" width="{W-12}" height="{h}" fill="none" '
                 f'stroke="var(--line-2)" stroke-width="1"/>')
    seg_widths = []
    last_label_x = -999.0
    for i, (t, name, mins) in enumerate(segs):
        w = (W - 12) * mins / total
        seg_widths.append(w)
        op = ".10" if i % 2 == 0 else ".04"
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" '
                     f'fill="var(--ink)" opacity="{op}"/>')
        parts.append(f'<line x1="{x:.1f}" y1="{y}" x2="{x:.1f}" y2="{y+h}" '
                     f'stroke="var(--line-2)" stroke-width="0.8"/>')
        if w >= 34:
            parts.append(f'<text x="{x+4:.1f}" y="{y+h+15}" font-family="var(--mono)" '
                         f'font-size="9.5" fill="var(--ink-3)" letter-spacing="0.4">{name}</text>')
        if w >= 42 or i == 0:
            if x - last_label_x >= 44:
                parts.append(f'<text x="{x:.1f}" y="{y-10}" font-family="var(--mono)" font-size="9.5" '
                             f'fill="var(--ink-2)" letter-spacing="0.4">{t}</text>')
                last_label_x = x
        x += w
    parts.append(f'<line x1="{x:.1f}" y1="{y}" x2="{x:.1f}" y2="{y+h}" '
                 f'stroke="var(--line-2)" stroke-width="0.8"/>')
    parts.append(f'<text x="{x:.1f}" y="{y-10}" font-family="var(--mono)" font-size="9.5" '
                 f'fill="var(--ink-2)" text-anchor="end">14:30</text>')
    # 小时刻度
    for hh in range(7):
        tx = x - (W - 12) * (6 - hh) / 6
        parts.append(f'<line x1="{tx:.1f}" y1="{y+h}" x2="{tx:.1f}" y2="{y+h+4}" '
                     f'stroke="var(--line-2)" stroke-width="0.8"/>')
    parts.append("</svg>")
    return "".join(parts)


DOC_TMPL = """<!DOCTYPE html>
<html lang="zh-CN" data-theme="paper" data-fs="m"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{title} · 云计算项目备赛资料</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/site.css">
</head><body>
<div class="rail" id="rail"></div>
<header class="site-head"><div class="head-in">
  <a class="brand" href="./"><b>云计算项目备赛资料</b><span>SD-CLOUD-2026</span></a>
  <nav class="chapters">{nav}</nav>
  <div class="tools">
    <div class="fs"><button data-fs="s" title="小号字">小</button><button data-fs="m" title="中号字">中</button><button data-fs="l" title="大号字">大</button></div>
    <div class="theme"><button data-theme="paper" title="纸色主题">纸</button><button data-theme="ink" title="墨色主题">墨</button></div>
    <a class="gh" href="{gh}" target="_blank" rel="noopener">GITHUB</a>
  </div>
</div></header>

<div class="shell">
  <aside class="toc"><p class="toc-h">目录 / CONTENTS</p>{toc}</aside>
  <main class="article">
    <details class="toc-m"><summary>本页目录</summary>{toc}</details>
    <p class="doc-id">SD-CLOUD-2026 · <b>{num}</b> / 06 &nbsp;·&nbsp; {kind}</p>
    <h1>{title}</h1>
    <p class="deck">{desc}</p>
    <p class="byline">依据《第三届山东省职业技能大赛云计算项目技术工作文件》<i>·</i>阅读约 {mins} 分钟</p>
    <div class="prose">{body}</div>
    <nav class="pager">{prev}{next}</nav>
  </main>
</div>

<footer class="site-foot">
  <span>学习整理，非官方材料；评分细则以赛场裁判表为准。</span>
  <span><a href="./">总目录</a> · <a href="{gh}" target="_blank" rel="noopener">GitHub 仓库</a> · 2026-12</span>
</footer>
<script src="assets/site.js"></script>
</body></html>
"""

INDEX = """<!DOCTYPE html>
<html lang="zh-CN" data-theme="paper" data-fs="m"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>云计算项目备赛资料 · 第三届山东省职业技能大赛</title>
<meta name="description" content="依据第三届山东省职业技能大赛云计算项目技术工作文件整理的备赛资料：赛制解读、12 周训练计划、六小时作战手册、架构分自查、故障演练与样题复现。">
<link rel="stylesheet" href="assets/site.css">
</head><body>
<div class="rail" id="rail"></div>
<header class="site-head"><div class="head-in">
  <a class="brand" href="./"><b>云计算项目备赛资料</b><span>SD-CLOUD-2026</span></a>
  <nav class="chapters">{nav}</nav>
  <div class="tools">
    <div class="fs"><button data-fs="s" title="小号字">小</button><button data-fs="m" title="中号字">中</button><button data-fs="l" title="大号字">大</button></div>
    <div class="theme"><button data-theme="paper" title="纸色主题">纸</button><button data-theme="ink" title="墨色主题">墨</button></div>
    <a class="gh" href="{gh}" target="_blank" rel="noopener">GITHUB</a>
  </div>
</div></header>

<section class="cover">
  <p class="doc-id">SD-CLOUD-2026 · <b>00</b> / 06 &nbsp;·&nbsp; 总目录</p>
  <h1>备赛资料</h1>
  <p class="lead">依据《第三届山东省职业技能大赛云计算项目技术工作文件》（2026 年 12 月）整理。赛制与评分构成、训练计划、临场手册、评分自查、故障演练和样题复现，共六部分。</p>
  <p class="byline">第三届山东省职业技能大赛 · 云计算项目<i>·</i>约 4.2 万字<i>·</i>2026 年 12 月 17 日更新</p>
  <div class="start">
    <a class="primary" href="01.html">从赛制解读开始</a>
    <a class="secondary" href="{pdf}" target="_blank" rel="noopener">官方技术文件（PDF）</a>
  </div>
</section>

<section class="facts">
  <table>
    <tr><th>形式</th><td><b>单人赛</b>，1 人 1 工位，共 16 个工位</td></tr>
    <tr><th>时长</th><td><b>6 小时</b>（8:30–14:30，午餐 11:40–12:10 计入赛时）</td></tr>
    <tr><th>评分</th><td>面板分 <b>60</b>（GameDay 平台自动）＋架构分 <b>40</b>（裁判评分）</td></tr>
    <tr><th>技术栈</th><td>VPC / EC2 / ELB / Auto Scaling / RDS(MySQL) / EFS</td></tr>
  </table>
</section>

<section class="index">
  <div class="sec-h"><h2>六小时赛程</h2><span>08:30 — 14:30</span></div>
  <div class="ruler">{ruler}</div>
  <div class="ruler-cap">
    <span>按《六小时作战手册》的训练分配绘制，官方赛程为 8:30–14:30。</span>
    <a href="03.html">查看手册 →</a>
  </div>

  <div class="sec-h"><h2>目录</h2><span>CONTENTS</span></div>
  <ol class="list">
    {items}
  </ol>

  <div class="sec-h"><h2>配套实验室</h2><span>LAB</span></div>
  <p class="sec-note">代码在仓库中，可下载运行；文档页内给出每个脚本的用途与执行顺序。</p>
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
        out.append(f'<a{cls} href="{d[1]}" aria-label="{d[2]} {short[d[2]]}"><b>{d[2]}</b>{short[d[2]]}</a>')
    return "".join(out)


def main():
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with open(os.path.join(OUT, "assets", "site.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    with open(os.path.join(OUT, "assets", "site.js"), "w", encoding="utf-8") as f:
        f.write(JS)

    items = []
    for idx, (fname, out_html, num, title, kind, desc) in enumerate(DOCS):
        path = os.path.join(SRC, fname)
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        body_md = re.sub(r"\A#\s+.+\n", "", raw)
        body = markdown.Markdown(
            extensions=["tables", "fenced_code", "toc", "sane_lists"],
            extension_configs={"toc": {"permalink": False}},
        ).convert(rewrite_links(body_md))
        body = postprocess(body)

        toc_md = markdown.Markdown(extensions=["toc"])
        toc_md.convert(rewrite_links(body_md))
        toc = toc_html(toc_md.toc_tokens)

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
        items.append(
            f'<li><a href="{out_html}"><span class="no">{num}</span>'
            f'<span class="t">{title}</span><span class="m">{mins} MIN</span>'
            f'<span class="d">{desc}</span></a></li>'
        )

    index = INDEX.format(
        nav=nav_html(),
        items="\n    ".join(items),
        ruler=ruler_svg(),
        gh=GH,
        lab=f"{GH}/tree/main/" + urllib.parse.quote("03-实战实验室/第三届省赛样题"),
        pdf=f"{GH}/blob/main/" + urllib.parse.quote(
            "05-题库与模拟考/公开赛题归档/02_山东省赛/第三届山东省职业技能大赛_云计算项目技术工作文件.pdf"),
    )
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    print("built", len(DOCS), "docs")


if __name__ == "__main__":
    main()
