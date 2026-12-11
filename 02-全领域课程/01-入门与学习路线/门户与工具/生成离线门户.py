# -*- coding: utf-8 -*-
"""按 DESIGN.md（Kimi K3 风格）生成完全离线的单文件学习门户。"""
import os, re, html, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "index.html")

def inline(s):
    s = html.escape(s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s

def md_to_html(md, docid):
    lines, out, code, table = md.split('\n'), [], [], []
    in_code, list_stack, cb = False, [], [0]
    def flush_table():
        if not table: return
        rows = [r for r in table if not re.match(r'^\s*\|[\s:\-\|]+\|\s*$', r)]
        if not rows: table.clear(); return
        out.append('<div class="tw"><table>')
        for i, r in enumerate(rows):
            cells = [c.strip() for c in r.strip().strip('|').split('|')]
            tag = 'th' if i == 0 else 'td'
            out.append('<tr>' + ''.join(f'<{tag}>{inline(c)}</{tag}>' for c in cells) + '</tr>')
        out.append('</table></div>'); table.clear()
    def close_lists():
        while list_stack: out.append(f'</{list_stack.pop()}>')
    for raw in lines:
        s = raw.rstrip()
        if s.strip().startswith('```'):
            if in_code:
                out.append('<pre><code>' + html.escape('\n'.join(code)) + '</code></pre>')
                code.clear(); in_code = False
            else:
                flush_table(); close_lists(); in_code = True
            continue
        if in_code: code.append(raw); continue
        if s.strip().startswith('|'): close_lists(); table.append(s); continue
        if table: flush_table()
        m = re.match(r'^(#{1,6})\s+(.*)', s)
        if m:
            close_lists(); lvl = len(m.group(1))
            out.append(f'<h{lvl}>{inline(m.group(2).strip())}</h{lvl}>'); continue
        if not s.strip(): close_lists(); continue
        if s.strip().startswith('---'): close_lists(); out.append('<hr>'); continue
        if s.strip().startswith('>'):
            close_lists(); out.append('<blockquote>' + inline(s.strip()[1:].strip()) + '</blockquote>'); continue
        mt = re.match(r'^(\s*)-\s+\[([ xX])\]\s+(.*)', s)
        if mt:
            if not list_stack or list_stack[-1] != 'ul': close_lists(); out.append('<ul class="tasks">'); list_stack.append('ul')
            cb[0] += 1; checked = ' checked' if mt.group(2).lower() == 'x' else ''
            cid = f'{docid}-cb{cb[0]}'
            out.append(f'<li class="task"><input type="checkbox" id="{cid}"{checked}><label for="{cid}">{inline(mt.group(3))}</label></li>'); continue
        mb = re.match(r'^\s*[-*]\s+(.*)', s)
        if mb:
            if not list_stack or list_stack[-1] != 'ul': close_lists(); out.append('<ul>'); list_stack.append('ul')
            out.append('<li>' + inline(mb.group(1)) + '</li>'); continue
        mn = re.match(r'^\s*\d+\.\s+(.*)', s)
        if mn:
            if not list_stack or list_stack[-1] != 'ol': close_lists(); out.append('<ol>'); list_stack.append('ol')
            out.append('<li>' + inline(mn.group(1)) + '</li>'); continue
        close_lists(); out.append('<p>' + inline(s.strip()) + '</p>')
    flush_table(); close_lists()
    if in_code and code: out.append('<pre><code>' + html.escape('\n'.join(code)) + '</code></pre>')
    return '\n'.join(out)

docs = []
SKIP_DOCS = {'DESIGN.md'}
for p in sorted(glob.glob(os.path.join(ROOT, '*.md'))) + \
         sorted(glob.glob(os.path.join(ROOT, '99_原始素材', '调研_*.md'))):
    name = os.path.basename(p)
    if name in SKIP_DOCS:
        continue
    if os.path.dirname(p) != ROOT:
        name = '调研·' + name
    with open(p, encoding='utf-8-sig') as f: md = f.read()
    m_num = re.match(r'^(\d+)_', name)
    docs.append({'name': name, 'title': name[:-3], 'num': m_num.group(1) if m_num else '',
                 'html': md_to_html(md, 'd' + str(len(docs)))})

docnav = '\n'.join(
    f'<button class="doc-link" data-doc="{i}" onclick="openDoc({i})"><span class="dn">{html.escape(d["num"])}</span>{html.escape(d["title"])}</button>'
    for i, d in enumerate(docs)
)
pages = '\n'.join(
    f'<article class="docpage" id="doc{i}"><div class="doccrumb">文档库 / {html.escape(d["title"])}</div><h1>{html.escape(d["title"])}</h1>{d["html"]}</article>'
    for i, d in enumerate(docs)
)

STAGES = [
 ("01","打地基","Linux + 网络 + AWS 账号 + 计费护栏","2 周"),
 ("02","AWS 核心","VPC/EC2/SG/ELB/ASG/S3/RDS/IAM，30 个 lab","4 周"),
 ("03","容器编排","Docker → K8s → Helm → ArgoCD → Terraform","3 周"),
 ("04","CNCF 生态","Prometheus/Istio/Falco/Kyverno/Crossplane 全跑通","2 周"),
 ("05","排障竞赛","AWS GameDay + JAM，限时 6h/4h 模拟","3 周"),
 ("06","专项突破","OpenStack 私有云 + Python 运维 + AI 服务","2 周"),
 ("07","模拟冲刺","全真计时 + 错题本 + 肌肉记忆","持续"),
]
stage_html = ''.join(
 f'<div class="stage"><div class="st-num">{n}</div><div class="st-body"><h3>{t}</h3><p>{d}</p></div><span class="st-time">{w}</span></div>'
 for n,t,d,w in STAGES)

QUESTIONS = [
 ("搭建 · AWS","创建 VPC 10.0.0.0/16，2 公有子网跨 2 AZ，NAT Gateway，EC2 User-Data 安装 httpd 输出 'Welcome to WSC'。","VPC 向导 2AZ + IGW + NAT；安全组 80 全网/22 本机；User-Data yum install httpd + echo index.html + systemctl start。"),
 ("排障 · GameDay","ALB 访问返回 503，Target Group 健康检查失败，列出 5 项排查。","后端 SG 放行 ALB 端口；应用监听 0.0.0.0:80；健康检查路径返回 200；路由/NACL；实例网络。"),
 ("IAM","用户能列出 EC2 但不能启动，最少权限？","ec2:RunInstances + 对 AMI/子网/SG/IAM Profile 的必要权限，而非 ec2:*。"),
 ("架构","高并发读多写少网站的数据库层方案？","读写分离 + 只读副本 + ElastiCache 缓存；进阶 CQRS。"),
 ("容器 · 国赛","K8s Pod CrashLoopBackOff，写 3 个排查命令。","kubectl describe pod / logs --previous / get events --sort-by。"),
 ("Linux · 省赛","NFS 挂载失败，写排查步骤。","exportfs -v、/etc/exports 网段、showmount -e、mount -t nfs、fstab _netdev、防火墙 2049。"),
 ("成本","白天使用 EC2，整月运行如何省钱？","EventBridge+Lambda 夜间停止 + Savings Plans/Spot。"),
 ("安全","S3 桶意外公开，立即阻断与长期预防？","Block Public Access；SCP 禁公开；Config 规则；CloudTrail 审计。"),
]
q_html = ''.join(
 f'<details class="q"><summary><span class="qtag">{c}</span>{html.escape(q)}</summary><p><strong>参考：</strong>{html.escape(a)}</p></details>'
 for c,q,a in QUESTIONS)

tpl = r'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>云计算公社 · 离线学习门户</title><style>
:root{--bg:#0f1115;--surface:#171a21;--surface2:#1e222b;--border:#2a2f3a;--text:#e8e5de;--muted:#8b93a1;--accent:#e8a33d;--accent2:#4fb0a5;--danger:#d9604f}
body.light{--bg:#f4f1ea;--surface:#fffdf8;--surface2:#efe9dd;--border:#d8d0c2;--text:#22201c;--muted:#6f6a60;--accent:#b26a00;--accent2:#1f7a70;--danger:#b3382a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font-family:"PingFang SC","Microsoft YaHei","Segoe UI",sans-serif;line-height:1.7;font-size:14px}
.serif{font-family:"Noto Serif SC","Songti SC","Source Han Serif SC",Georgia,serif}
code,pre,.mono{font-family:"IBM Plex Mono","JetBrains Mono",Consolas,monospace}
a{color:var(--accent2);text-decoration:none}a:hover{text-decoration:underline}
#rail{position:fixed;inset:0 auto 0 0;width:252px;background:var(--surface);border-right:1px solid var(--border);padding:22px 14px;overflow-y:auto;z-index:5}
.brand{display:flex;align-items:baseline;gap:8px;padding:0 8px 18px;border-bottom:1px solid var(--border);margin-bottom:14px}
.brand b{font-size:19px;color:var(--accent)}.brand small{font-size:10px;color:var(--muted);letter-spacing:.14em}
.nav-h{font-size:10px;color:var(--muted);letter-spacing:.16em;padding:14px 8px 6px;text-transform:uppercase}
.nav-b{display:block;width:100%;text-align:left;border:0;background:transparent;color:var(--text);padding:8px 10px;border-radius:7px;cursor:pointer;font-size:13px;margin:1px 0}
.nav-b:hover{background:var(--surface2)}.nav-b.on{background:var(--accent);color:#16110a;font-weight:700}
.doc-link{display:block;width:100%;text-align:left;border:0;background:transparent;color:var(--muted);padding:4px 8px;cursor:pointer;font-size:11.5px;border-left:2px solid transparent;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.doc-link:hover{color:var(--text);border-left-color:var(--accent2)}.dn{display:inline-block;width:22px;color:var(--accent);font-size:10px}
#main{margin-left:252px;min-height:100vh}
#top{position:sticky;top:0;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--border);padding:12px 38px;display:flex;gap:10px;align-items:center;z-index:4}
#q{background:var(--surface);border:1px solid var(--border);color:var(--text);padding:8px 12px;border-radius:7px;width:280px;font-size:12px}
.btn{background:var(--surface);border:1px solid var(--border);color:var(--text);padding:8px 13px;border-radius:7px;cursor:pointer;font-size:12px}
.btn:hover{border-color:var(--accent)}.spacer{flex:1}#prog{color:var(--muted);font-size:11px}
.wrap{max-width:1140px;padding:34px 38px 80px;margin:0 auto}
.view{display:none}.view.on{display:block}
/* hero: asymmetric 55/45 */
.hero{display:grid;grid-template-columns:55fr 45fr;gap:34px;align-items:start;padding:22px 0 40px}
.hero h1{font-size:44px;line-height:1.18;margin:0 0 18px;font-weight:700}.hero h1 em{font-style:normal;color:var(--accent)}
.lede{font-size:15px;color:var(--muted);max-width:520px;margin:0 0 26px}
.cta{display:flex;gap:10px;flex-wrap:wrap}.primary{background:var(--accent);color:#16110a;border:1px solid var(--accent);padding:11px 20px;border-radius:8px;font-weight:700;cursor:pointer}
.panel{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:20px}
.panel h3{margin:0 0 14px;font-size:13px;color:var(--muted);letter-spacing:.08em;text-transform:uppercase}
.stat{display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid var(--border);font-size:13px}.stat:last-child{border:0}
.stat b{color:var(--accent)}.ring{height:7px;background:var(--surface2);border-radius:4px;overflow:hidden;margin-top:12px}.ring i{display:block;height:100%;background:var(--accent2);width:0%;transition:width .16s}
.section-h{font-size:24px;margin:14px 0 6px}.section-sub{color:var(--muted);margin:0 0 24px;font-size:13px}
/* stages: timeline, not cards */
.stage{display:grid;grid-template-columns:52px 1fr auto;gap:16px;padding:14px 0;border-bottom:1px solid var(--border);align-items:start}
.st-num{font-family:"Noto Serif SC",serif;font-size:22px;color:var(--accent)}.st-body h3{margin:0 0 3px;font-size:15px}.st-body p{margin:0;color:var(--muted);font-size:12.5px}.st-time{color:var(--accent2);font-size:11px;white-space:nowrap}
/* library list */
.list{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px}
.libitem{background:var(--surface);border:1px solid var(--border);border-left:3px solid var(--accent2);border-radius:8px;padding:13px 15px;cursor:pointer;text-align:left;color:var(--text);font-size:13px}
.libitem:hover{border-left-color:var(--accent);background:var(--surface2)}.libitem small{display:block;color:var(--muted);font-size:10.5px;margin-top:4px}
/* questions */
.q{background:var(--surface);border:1px solid var(--border);border-radius:9px;margin:9px 0;padding:12px 16px}
.q summary{cursor:pointer;font-size:13.5px}.qtag{display:inline-block;background:var(--surface2);color:var(--accent);padding:2px 8px;border-radius:5px;font-size:10.5px;margin-right:8px}
.q p{color:var(--muted);font-size:12.5px;margin:12px 0 2px}
/* lab / community */
.cmd{background:var(--surface);border:1px solid var(--border);border-radius:9px;padding:14px 16px;margin:10px 0;font-size:12.5px;overflow-x:auto;color:var(--accent2)}
.note{width:100%;background:var(--surface);border:1px solid var(--border);border-radius:8px;color:var(--text);padding:12px;font-size:13px;min-height:100px}
.notes{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.note-card{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:12px 14px;font-size:12.5px;white-space:pre-wrap;margin-top:8px}
.note-card small{color:var(--muted);display:block;margin-top:8px}
/* reader */
.doccrumb{font-size:11px;color:var(--muted);margin-bottom:10px}
.docpage{display:none}.docpage.on{display:block;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:30px 34px}
.docpage h1{font-size:28px;border-bottom:2px solid var(--accent);padding-bottom:10px;margin-top:0}
.docpage h2{font-size:19px;color:var(--accent);margin-top:26px}.docpage h3{font-size:15px;margin-top:20px}
.docpage p,.docpage li{font-size:13.5px}.docpage code{background:var(--surface2);padding:2px 5px;border-radius:4px;color:var(--accent2)}
.docpage pre{background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:13px;overflow-x:auto}.docpage pre code{background:transparent;padding:0;color:var(--text)}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:12.5px;margin:12px 0}th,td{border:1px solid var(--border);padding:7px 9px;text-align:left}th{background:var(--surface2)}
blockquote{border-left:3px solid var(--accent2);margin:12px 0;padding:6px 14px;background:var(--surface2);color:var(--muted)}
hr{border:0;border-top:1px solid var(--border);margin:22px 0}
ul.tasks{list-style:none;padding-left:2px}.task{display:flex;gap:8px;align-items:center}.task input{accent-color:var(--accent2)}
@media(max-width:900px){#rail{position:static;width:100%;height:auto;padding:12px 16px}#rail .nav-h,#rail .doc-link{display:none}.brand{padding-bottom:10px;margin-bottom:8px}.nav-b{display:inline-block;width:auto;margin:2px 2px 2px 0;font-size:12px}#main{margin-left:0}#top{padding:10px 16px;flex-wrap:wrap;position:static}.wrap{padding:20px 16px}.hero{grid-template-columns:1fr}.hero h1{font-size:32px}.notes{grid-template-columns:1fr}.q{font-size:12px}}
</style></head><body>
<div id="rail"><div class="brand"><b>☁ 云计算公社</b><small>OFFLINE</small></div>
<button class="nav-b on" data-v="home" onclick="view('home')">⌂ 总览 · 今日</button>
<button class="nav-b" data-v="path" onclick="view('path')">↗ 学习路径</button>
<button class="nav-b" data-v="library" onclick="view('library')">▤ 文档库</button>
<button class="nav-b" data-v="bank" onclick="view('bank')">◇ 比赛题库</button>
<button class="nav-b" data-v="lab" onclick="view('lab')">⚙ 实验环境</button>
<button class="nav-b" data-v="community" onclick="view('community')">✎ 学习公社</button>
<div class="nav-h">全部文档</div>__DOCNAV__</div>
<div id="main"><div id="top"><input id="q" placeholder="🔍 搜索文档…" oninput="filterDocs()">
<button class="btn" onclick="toggleTheme()">◐ 主题</button><button class="btn" onclick="view('home')">⌂ 首页</button>
<span class="spacer"></span><span id="prog"></span></div>
<div class="wrap">
<section class="view on" id="v-home"><div class="hero">
<div><h1 class="serif">从零基础，到<br><em>比赛手到擒来</em></h1>
<p class="lede">__N__ 篇全离线文档、比赛真题、实验环境、打卡社区。断网也能学，按路径走，AWS 省赛国赛世赛一套打通。</p>
<div class="cta"><button class="primary" onclick="location.href='实战课程.html'">🚀 进入实战课程（真动手）</button><button class="btn" onclick="view('path')">看学习路径</button><button class="btn" onclick="view('bank')">刷比赛真题</button></div>
</div>
<div class="panel"><h3>今日状态</h3><div class="stat"><span>文档总数</span><b>__N__ 篇</b></div><div class="stat"><span>题库</span><b>8 道模拟题</b></div><div class="stat"><span>真题来源</span><b>世赛/国赛/省赛</b></div><div class="stat"><span>离线可用</span><b>是</b></div><div class="ring"><i id="bar"></i></div><p style="font-size:11px;color:var(--muted)" id="progtxt">完成度 0%</p></div>
</div>
<h2 class="serif section-h">下一步做什么</h2><p class="section-sub">不是给你一堆链接，是给你一条路。</p>
<div class="stage"><div class="st-num">01</div><div class="st-body"><h3>打开学习路径</h3><p>7 阶段，从 Linux 到 GameDay 排障，每阶段有明确产出。</p></div><button class="btn" onclick="view('path')">进入</button></div>
<div class="stage"><div class="st-num">02</div><div class="st-body"><h3>本地实验环境</h3><p>Docker / 虚拟机命令已备好，照着敲就能跑起来。</p></div><button class="btn" onclick="view('lab')">进入</button></div>
<div class="stage"><div class="st-num">03</div><div class="st-body"><h3>比赛题库</h3><p>搭建/排障/IAM/架构，附真实资料下载入口。</p></div><button class="btn" onclick="view('bank')">进入</button></div>
</section>
<section class="view" id="v-path"><h1 class="serif section-h">零基础 → 极致：7 阶段</h1><p class="section-sub">世赛 Skill 53 / 国赛 GZ075 / 省赛 AWS 通用路线。</p>__STAGES__
<div class="cmd">每阶段验收：能不看笔记复现 → 计时完成 → 写错题本 → 进入下一阶段。</div></section>
<section class="view" id="v-library"><h1 class="serif section-h">文档库</h1><p class="section-sub">点击任意文档进入阅读，全部离线。</p><div class="list">__LIB__</div></section>
<section class="view" id="v-bank"><h1 class="serif section-h">比赛题库</h1><p class="section-sub">模拟题 + 真题入口。先自己做，再展开答案。</p>__Q__
<h2 class="serif section-h">真题官方入口</h2><p class="section-sub">这些需要联网下载。</p>
<div class="cmd"><a href="https://github.com/WorldSkills-Asia-2025/cloud-computing" target="_blank">WorldSkills Asia 2025 · 公开架构 PDF</a><br>
<a href="https://aws.amazon.com/gameday/" target="_blank">AWS GameDay 官方练习场</a><br>
<a href="https://jam.awsevents.com" target="_blank">AWS Jam 限时解题沙盒</a><br>
<a href="https://www.w3schools.com/aws/aws_exercises.php" target="_blank">W3Schools AWS 练习题（带答案）</a><br>
<a href="https://worldskills.org/what/projects/wsos/" target="_blank">WorldSkills 职业标准 WSOS</a></div></section>
<section class="view" id="v-lab"><h1 class="serif section-h">实验环境</h1><p class="section-sub">本地动手，命令直接复制到终端。</p>
<div class="cmd">docker run -d -p 8080:80 --name mynginx nginx<br># 浏览器打开 http://localhost:8080</div>
<div class="cmd">docker run -d -p 3306:3306 -e MYSQL_ROOT_PASSWORD=Skills39 --name mymysql mysql:8<br>mysql -h 127.0.0.1 -u root -pSkills39</div>
<div class="cmd">docker run -d -p 6379:6379 --name myredis redis<br>redis-cli -h 127.0.0.1</div>
<div class="cmd"><b>Lab1 Web 栈</b>：双击 实战环境/启动Lab1.bat（nginx+MySQL+Redis+PMA）</div>
<div class="cmd"><b>Lab2 Linux 网络</b>：双击 实验环境/启动Lab2.bat（DNS/SSH/NFS/Apache）</div>
<div class="cmd"><b>Lab3 AWS VPC</b>：Terraform 配置在 实验环境/lab3-aws-vpc/（需 AWS 账号）</div>
<div class="cmd">详见文档：实验环境/本地实验环境搭建.md　·　52_AWS免费资源薅羊毛.md</div>
<p style="margin-top:18px"><button class="primary" onclick="location.href='实战课程.html'">🚀 打开 8 模块 25 个实战实验（原理/命令/排查/自测批改）</button></p></section>
<section class="view" id="v-community"><h1 class="serif section-h">学习公社</h1><p class="section-sub">写下今天学到的、卡住的、解决的。内容只存在你本机。</p>
<div class="notes"><div><h3 style="font-size:14px;margin:0 0 8px">今日笔记</h3><textarea class="note" id="note" placeholder="今天学了什么？卡在哪里？怎么解决的？"></textarea><button class="primary" style="margin-top:8px" onclick="saveNote()">存入公社</button></div>
<div><h3 style="font-size:14px;margin:0 0 8px">我的笔记</h3><div id="notes"></div></div></div></section>
__PAGES__
</div></div>
<script>
const N=__N__;
function view(v){
 document.querySelectorAll('.view').forEach(x=>x.classList.toggle('on',x.id==='v-'+v));
 document.querySelectorAll('.nav-b').forEach(b=>b.classList.toggle('on',b.dataset.v===v));
 window.scrollTo(0,0); if(v!=='reader')location.hash=v;
}
function openDoc(i){
 document.querySelectorAll('.view').forEach(x=>x.classList.remove('on'));
 document.querySelectorAll('.docpage').forEach((p,j)=>p.classList.toggle('on',j===i));
 document.getElementById('doc'+i).classList.add('on');
 window.scrollTo(0,0);location.hash='doc'+i;
}
function filterDocs(){const q=document.getElementById('q').value.toLowerCase();
 document.querySelectorAll('.doc-link').forEach(b=>b.style.display=b.textContent.toLowerCase().includes(q)?'block':'none');
 document.querySelectorAll('.libitem').forEach(b=>b.style.display=b.textContent.toLowerCase().includes(q)?'block':'none');}
function toggleTheme(){document.body.classList.toggle('light');}
function upd(){const a=document.querySelectorAll('.docpage input[type=checkbox]');const c=document.querySelectorAll('.docpage input[type=checkbox]:checked');
 const p=a.length?Math.round(c.length/a.length*100):0;
 document.getElementById('prog').textContent='✅ '+c.length+'/'+a.length;
 document.getElementById('bar').style.width=p+'%';document.getElementById('progtxt').textContent='完成度 '+p+'%';}
document.addEventListener('change',e=>{if(e.target.matches('.docpage input[type=checkbox]')){localStorage.setItem('cb-'+e.target.id,e.target.checked?'1':'0');upd();}});
function saveNote(){const t=document.getElementById('note').value.trim();if(!t)return;
 const arr=JSON.parse(localStorage.getItem('notes')||'[]');arr.unshift({t,d:new Date().toLocaleString('zh-CN')});localStorage.setItem('notes',JSON.stringify(arr.slice(0,30)));
 document.getElementById('note').value='';renderNotes();}
function renderNotes(){const arr=JSON.parse(localStorage.getItem('notes')||'[]');
 document.getElementById('notes').innerHTML=arr.map(n=>'<div class="note-card">'+escapeHtml(n.t)+'<small>'+escapeHtml(n.d)+'</small></div>').join('')||'<p style="color:var(--muted);font-size:12px">还没有笔记，写下第一条吧。</p>';}
function escapeHtml(s){return s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
window.addEventListener('DOMContentLoaded',()=>{
 document.querySelectorAll('.docpage input[type=checkbox]').forEach(x=>x.checked=localStorage.getItem('cb-'+x.id)==='1');
 upd();renderNotes();
 const h=location.hash.replace('#','');
 if(h.startsWith('doc')){openDoc(parseInt(h.slice(3))||0);}else if(['path','library','bank','lab','community'].includes(h)){view(h);}else{view('home');}
});
</script></body></html>'''

doclib = ''.join(
 f'<button class="libitem" data-doc="{i}" onclick="openDoc({i})">{html.escape(d["title"])}<small>文档 {i:02d} · 离线可读</small></button>'
 for i, d in enumerate(docs))

out = (tpl.replace('__DOCNAV__', docnav).replace('__PAGES__', pages)
       .replace('__LIB__', doclib).replace('__STAGES__', stage_html).replace('__Q__', q_html)
       .replace('__N__', str(len(docs))))
with open(OUT, 'w', encoding='utf-8') as f: f.write(out)
print('生成完成:', OUT, '文档数:', len(docs), '大小:', len(out))
