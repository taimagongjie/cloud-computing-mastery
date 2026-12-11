# -*- coding: utf-8 -*-
"""生成交互式实战课程 HTML（零基础 → 真会 → 比赛）。

每个实验包含：目标 / 原理讲解 / 环境 / 分步命令(含预期输出) / 踩坑排查 / 验收标准 / 自测题(即时批改)。
数据结构：
MODULES = [{id,title,icon,desc,labs:[{
  t, goal, env, why, theory:[{h, p}],
  steps:[{c, d, out}],           # c=命令, d=说明, out=预期输出(可空)
  pitfalls:[{sym, cause, fix}],    # 踩坑排查
  verify, quiz:[{q, options, ans, why}]
}]}]
"""
import os, html, json

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "实战课程.html")

# ============================================================
# 数据：先 AWS 主线（人社口/世赛选拔），后省赛三模块（教育口）
# ============================================================
MODULES = [
# ------------------------------------------------------------
# 模块一 Linux 命令行与系统基础（两条赛道共用地基）
# ------------------------------------------------------------
{"id":"m1","title":"模块一 · Linux 命令行与系统基础","icon":"01","tag":"地基","desc":"不会 Linux 就学不了云。命令敲到手熟，报错看得懂。","labs":[
 {"t":"Lab 1.1 终端与文件操作","goal":"会在 Linux 里移动、查看、创建、复制、删除文件","env":"本地终端（Windows 用 PowerShell / WSL，或 Docker 容器 docker run -it --rm alpine sh）",
  "why":"所有云实验都在 Linux 上；文件操作是最基本的肌肉记忆，比赛自动化判分靠命令行。",
  "theory":[
    {"h":"目录与路径","p":"Linux 是单根目录树：/ 是根；~ 代表当前用户家目录；. 当前目录、.. 上一级。绝对路径从 / 写起，相对路径从当前目录找。"},
    {"h":"常用读写命令","p":"pwd 看当前目录；ls -l 看详情；mkdir -p 递归建目录；echo 重定向 > 写文件、>> 追加；cat 查看；cp 复制；rm 删除（rm -rf 不可逆，先看清路径再回车）。"},
  ],
  "steps":[
    {"c":"pwd && whoami","d":"查看当前目录和当前用户","out":"/root\nroot"},
    {"c":"mkdir -p ~/lab1/docs && cd ~/lab1/docs","d":"递归创建并进入目录","out":"（无输出即成功）"},
    {"c":"echo 'Hello WSC' > hello.txt && cat hello.txt","d":"写入文件并查看内容","out":"Hello WSC"},
    {"c":"ls -la","d":"列出目录全部内容（含隐藏文件、权限、时间）","out":"能看到 hello.txt，权限列类似 -rw-r--r--"},
    {"c":"cp hello.txt hello2.txt && rm hello2.txt && ls -la","d":"复制一份再删除，确认只剩原文件","out":"hello.txt 保留，hello2.txt 已消失"},
  ],
  "pitfalls":[
    {"sym":"mkdir: cannot create directory","cause":"父目录不存在或无权限","fix":"用 mkdir -p 递归创建；检查目标目录归属"},
    {"sym":"cat: hello.txt: No such file or directory","cause":"当前目录不对，或文件在别的路径","fix":"先 pwd 看位置，再用 ls 找；必要时用绝对路径"},
  ],
  "verify":"ls -la 能看到 hello.txt；cat hello.txt 输出 Hello WSC；复制删除后目录里只剩 hello.txt。",
  "quiz":[
    {"q":"在 Linux 里，~ 代表什么？","options":["当前目录","当前用户家目录","上一级目录","根目录"],"ans":1,"why":"~ 是当前登录用户的家目录（如 /root、/home/demo）。"},
    {"q":"要递归创建多级目录（父目录不存在也能建），用哪个参数？","options":["mkdir -v","mkdir -p","mkdir -r","mkdir -f"],"ans":1,"why":"-p 会自动补齐中间缺失的父目录。"},
    {"q":"echo 'a' > f.txt 与 echo 'a' >> f.txt 的区别是？","options":["没有区别","> 覆盖写，>> 追加写","> 追加写，>> 覆盖写","> 只能写空文件"],"ans":1,"why":"> 截断原文件重写，>> 在文件末尾追加。"},
  ]},
 {"t":"Lab 1.2 用户、权限与 sudo","goal":"理解 chmod / chown / 用户切换 / 提权","env":"Docker 容器 docker run -it --rm alpine sh",
  "why":"云上权限错误是头号安全问题；比赛里经常要判断某个操作该用普通用户还是 root。",
  "theory":[
    {"h":"权限三元组","p":"文件权限分三组：所有者(u)、所属组(g)、其他人(o)。r=4 读、w=2 写、x=1 执行。600 = 只有所有者读写；755 = 所有者全权，其他人可读可执行。"},
    {"h":"用户与切换","p":"adduser 建用户；su - 用户 切换身份并加载其环境；sudo 以 root 身份执行单条命令。id 可查看当前 uid/gid/所属组。"},
  ],
  "steps":[
    {"c":"adduser -D demo && id demo","d":"创建用户 demo（-D 不设密码，便于练习）并查看身份","out":"uid=1000(demo) gid=1000(demo) ..."},
    {"c":"touch a.txt && chmod 600 a.txt && ls -l a.txt","d":"设为只有所有者可读写","out":"-rw------- 1 root root ..."},
    {"c":"chmod 755 a.txt && ls -l a.txt","d":"改为所有人可读、所有者可执行","out":"-rwxr-xr-x 1 root root ..."},
    {"c":"su - demo -c 'id'","d":"切到 demo 用户查看身份","out":"uid=1000(demo) gid=1000(demo) ..."},
  ],
  "pitfalls":[
    {"sym":"chmod: cannot access 'a.txt'","cause":"文件不存在或当前目录不对","fix":"先 ls 确认文件在当前目录"},
    {"sym":"su: unknown user demo","cause":"用户没创建成功","fix":"重跑 adduser，注意不同发行版命令差异（useradd/adduser）"},
  ],
  "verify":"ls -l 先后显示 -rw------- 和 -rwxr-xr-x；su - demo -c 'id' 返回 demo 的 uid。",
  "quiz":[
    {"q":"权限 755 对应下面哪一组？","options":["rw-------","rwxr-xr-x","rwx------","rw-rw-r--"],"ans":1,"why":"7=rwx，5=r-x，5=r-x → rwxr-xr-x。"},
    {"q":"想让文件只有所有者能读写，其他人均无任何权限，用哪个？","options":["chmod 644 f","chmod 600 f","chmod 777 f","chmod 750 f"],"ans":1,"why":"600 = u=rw，g/o 无权限。"},
    {"q":"su - demo 中的 - 起什么作用？","options":["删除用户","切换并加载 demo 的完整登录环境","强制提权","查看日志"],"ans":1,"why":"带 - 会先切到目标用户家目录并加载其 profile 环境变量。"},
  ]},
 {"t":"Lab 1.3 网络与进程排查","goal":"看懂 IP、路由、监听端口、进程，会做基础排障","env":"Docker 容器 / WSL2",
  "why":"排查云网络问题全靠这些命令：先分清是网络不通、服务没起，还是端口没监听。",
  "theory":[
    {"h":"三层排查顺序","p":"实例连不上：① 安全组/防火墙 ② 路由表 ③ 服务是否监听 ④ 监听地址是 127.0.0.1 还是 0.0.0.0。命令上依次用 ip addr / ip route / ss -ltnp / ps aux 验证。"},
  ],
  "steps":[
    {"c":"ip addr show","d":"查看网卡、IP、MAC（找 eth0/ens 的 inet 地址）","out":"inet 172.17.0.2/16 一类"},
    {"c":"ip route","d":"查看路由表，默认网关在 default 行","out":"default via 172.17.0.1 dev eth0"},
    {"c":"ss -ltnp","d":"查看所有 TCP 监听端口和对应进程","out":"LISTEN 0.0.0.0:80 或 127.0.0.1:xxx"},
    {"c":"ps aux | head","d":"查看进程列表前若干行","out":"USER PID %CPU ... 进程命令行"},
  ],
  "pitfalls":[
    {"sym":"ss: command not found","cause":"容器精简，缺 iproute2","fix":"apt-get install -y iproute2 或用 netstat -ltnp 代替"},
    {"sym":"服务只监听 127.0.0.1","cause":"应用绑定了回环地址，外部访问不到","fix":"改配置监听 0.0.0.0 或对应内网 IP，再重启服务"},
  ],
  "verify":"能说出网卡 IP、默认网关、正在监听的端口；能指出某个服务监听的是 127.0.0.1 还是 0.0.0.0。",
  "quiz":[
    {"q":"要查看本机正在监听的 TCP 端口，用哪条命令？","options":["ps aux","ss -ltnp","ip route","df -h"],"ans":1,"why":"ss -ltnp 列出监听中的 TCP 端口及进程。"},
    {"q":"一个 Web 服务外部访问拒绝连接，但本机 curl 正常，最可能？","options":["监听在 127.0.0.1","磁盘满了","时区不对","主机名太长"],"ans":0,"why":"绑定回环地址只接受本机连接，外部请求进不来。"},
    {"q":"查看默认网关（默认路由）用？","options":["ip addr","ip route","lsblk","uname -a"],"ans":1,"why":"default via <网关IP> dev <网卡> 就是默认路由。"},
  ]},
]},
# ------------------------------------------------------------
# 模块二 Docker 容器实战
# ------------------------------------------------------------
{"id":"m2","title":"模块二 · Docker 容器实战","icon":"02","tag":"容器","desc":"用真实容器练手，一键启动、一键销毁，零风险。","labs":[
 {"t":"Lab 2.1 启动第一个容器","goal":"运行 nginx 并在浏览器看到页面，会看日志、清理","env":"本机 Docker Desktop",
  "why":"容器是云原生的基石，AWS ECS/EKS、省赛容器云都建立在 Docker 之上。",
  "theory":[
    {"h":"镜像与容器","p":"镜像是只读模板，容器是镜像的运行实例。docker run 启动；-d 后台；-p 宿主端口:容器端口 做映射；--name 起名。docker ps 看运行中，docker logs 看日志，stop/rm 停止删除。"},
  ],
  "steps":[
    {"c":"docker run -d -p 8080:80 --name mynginx nginx","d":"后台启动 nginx，宿主 8080 映射到容器 80","out":"一串容器 ID"},
    {"c":"docker ps","d":"查看运行中的容器，确认 STATUS 为 Up","out":"mynginx  nginx  0.0.0.0:8080->80/tcp"},
    {"c":"curl http://localhost:8080","d":"验证 HTTP 返回（看到 Welcome to nginx）","out":"<h1>Welcome to nginx!</h1>"},
    {"c":"docker logs mynginx","d":"查看容器访问/错误日志","out":"172.x.x.x - GET / 200 一类访问记录"},
    {"c":"docker stop mynginx && docker rm mynginx","d":"停止并删除容器","out":"mynginx / mynginx"},
  ],
  "pitfalls":[
    {"sym":"port is already allocated","cause":"8080 端口被别的进程占用","fix":"换一个宿主端口，如 -p 8081:80；或先停掉占用进程"},
    {"sym":"docker: Cannot connect to the Docker daemon","cause":"Docker Desktop 没启动","fix":"启动 Docker Desktop，等托盘图标变绿再执行"},
  ],
  "verify":"浏览器访问 http://localhost:8080 看到 Welcome to nginx；docker logs 有 200 记录；最后能干净清理。",
  "quiz":[
    {"q":"-p 8080:80 的含义是？","options":["容器 8080 映射宿主 80","宿主 8080 映射容器 80","两个都是 80","只开 8080"],"ans":1,"why":"格式为 宿主端口:容器端口。"},
    {"q":"查看容器日志用？","options":["docker logs <名>","docker inspect <名>","docker top <名>","docker ps"],"ans":0,"why":"docker logs 输出容器标准输出/错误日志。"},
    {"q":"要以后台方式运行容器，加哪个参数？","options":["-it","-d","--rm","-v"],"ans":1,"why":"-d detached 后台运行；-it 是交互式前台。"},
  ]},
 {"t":"Lab 2.2 自己写 Dockerfile 构建镜像","goal":"写 Dockerfile、构建镜像、运行验证","env":"本机 Docker",
  "why":"比赛会要求写 Dockerfile（多阶段构建、减小体积是拿分点），这是基本功。",
  "theory":[
    {"h":"Dockerfile 常用指令","p":"FROM 指定基础镜像；WORKDIR 设工作目录；COPY 复制文件；RUN 构建时执行；CMD 容器启动命令。docker build -t 名:标签 . 构建，docker run --rm 运行后自动删。"},
  ],
  "steps":[
    {"c":"mkdir -p ~/lab2 && cd ~/lab2","d":"建练习目录","out":"（无输出）"},
    {"c":"printf 'FROM alpine\\nCMD [\"echo\",\"Hello from my image\"]\\n' > Dockerfile","d":"写入两行 Dockerfile","out":"（无输出）"},
    {"c":"docker build -t myimg .","d":"按 Dockerfile 构建镜像","out":"Successfully tagged myimg:latest"},
    {"c":"docker run --rm myimg","d":"运行并在退出后自动删除容器","out":"Hello from my image"},
  ],
  "pitfalls":[
    {"sym":"unable to find Dockerfile","cause":"build 上下文不对，或没在目录里执行","fix":"确认当前目录有 Dockerfile；build 末尾的 . 表示当前上下文"},
    {"sym":"CMD 写成 RUN 导致报错","cause":"RUN 是构建期命令，不能作为启动命令","fix":"启动命令用 CMD 或 ENTRYPOINT"},
  ],
  "verify":"docker build 成功打标签 myimg；docker run --rm myimg 输出 Hello from my image。",
  "quiz":[
    {"q":"Dockerfile 中容器启动时执行的命令用哪个指令？","options":["RUN","CMD","FROM","WORKDIR"],"ans":1,"why":"RUN 构建时执行，CMD 定义容器启动默认命令。"},
    {"q":"docker build -t myimg . 末尾的 . 表示？","options":["当前目录作为构建上下文","镜像版本号","忽略缓存","网络代理"],"ans":0,"why":". 是构建上下文路径，Docker 把该目录发给守护进程。"},
  ]},
 {"t":"Lab 2.3 完整 Web 栈（compose 编排）","goal":"一次启动 nginx+MySQL+Redis+phpMyAdmin 并验证","env":"实战环境/启动Lab1.bat（docker-compose）",
  "why":"这就是真实比赛环境的缩小版；compose 的启动顺序、健康检查、持久化是考点。",
  "theory":[
    {"h":"compose 编排","p":"docker-compose.yml 用 services 定义多容器；depends_on 控制启动顺序，但它不等服务就绪，需要配合 healthcheck；volumes 做数据持久化；端口映射对外暴露。"},
  ],
  "steps":[
    {"c":"双击 实战环境/启动Lab1.bat","d":"一键拉起完整栈（等价 docker compose up -d）","out":"4 个容器陆续 Started"},
    {"c":"浏览器打开 http://localhost:8080","d":"验证 nginx 前端","out":"看到站点页面"},
    {"c":"浏览器打开 http://localhost:8081","d":"登录 phpMyAdmin（用户 wsc 密码 Skills39）","out":"进入数据库管理界面"},
    {"c":"docker exec -it lab1-mysql mysql -uwsc -pSkills39 -e 'SHOW DATABASES;'","d":"在容器里查数据库列表","out":"能看到 wscdb"},
    {"c":"双击 实战环境/停止Lab1.bat","d":"清理环境（等价 docker compose down）","out":"容器停止移除"},
  ],
  "pitfalls":[
    {"sym":"容器一直 Restarting","cause":"依赖的数据库没就绪就启动，或配置密码不一致","fix":"看 docker logs；用 healthcheck 让应用等数据库就绪"},
    {"sym":"8080/8081 打不开","cause":"端口被占或容器没起来","fix":"docker ps 看状态；换端口；docker logs 查错"},
  ],
  "verify":"4 个容器都运行；PMA 能登录；命令行能查到 wscdb；最后能完整清理。",
  "quiz":[
    {"q":"depends_on 只保证启动顺序，要等数据库真正就绪应配合？","options":["--force","healthcheck","-d","restart:always"],"ans":1,"why":"depends_on 不等服务可用，healthcheck 才能判断就绪并控制启动条件。"},
    {"q":"compose 里用什么做数据持久化，避免删库丢数据？","options":["ports","volumes","environment","image"],"ans":1,"why":"volumes 把容器内数据挂到宿主/命名卷，容器重建后保留。"},
  ]},
]},
# ------------------------------------------------------------
# 模块三 AWS 核心基础设施（人社口/世赛选拔主线）
# ------------------------------------------------------------
{"id":"m3","title":"模块三 · AWS 核心基础设施","icon":"03","tag":"AWS","desc":"VPC、EC2、安全组、ELB、ASG。先在无账号下练 CLI 语法与架构，有账号后上真环境。","labs":[
 {"t":"Lab 3.1 第一个 VPC 与网络拓扑","goal":"理解公网/私网、IGW、路由表、子网划分，能画出流量走向","env":"有账号用 AWS Free Tier；无账号先在纸上/CLI skeleton 练（见 60 方案）",
  "why":"VPC 是所有 AWS 比赛的第一题。先把拓扑想清楚，再动手建。",
  "theory":[
    {"h":"VPC 网络模型","p":"VPC 是你在云上的私有网络（如 10.0.0.0/16）。子网分公有子网（路由指向互联网网关 IGW，可绑公网 IP）和私有子网（只能经 NAT 网关出网）。路由表决定流量去哪；安全组是有状态防火墙，控制实例入/出站。"},
    {"h":"高可用原则","p":"跨 2 个可用区（AZ）各放公有/私有子网；ELB 在公有子网，后端实例在私有子网；这样单 AZ 故障时另一 AZ 仍对外服务。"},
  ],
  "steps":[
    {"c":"控制台 → VPC → 创建 VPC → VPC and more","d":"用向导创建 10.0.0.0/16，2 AZ，2 公有 + 2 私有子网","out":"生成 vpc、subnet、IGW、路由表、NAT 一整套"},
    {"c":"查看公有子网路由表","d":"确认公有子网有 0.0.0.0/0 → IGW 的路由","out":"Destination 0.0.0.0/0  Target igw-xxx"},
    {"c":"查看私有子网路由表","d":"确认私有子网默认路由指向 NAT Gateway","out":"Destination 0.0.0.0/0  Target nat-xxx"},
    {"c":"记下 2 个 AZ 名称","d":"后面 ELB/ASG 要跨这两个 AZ","out":"如 us-east-1a、us-east-1b"},
  ],
  "pitfalls":[
    {"sym":"实例拿到公网 IP 却上不了网","cause":"公有子网路由没挂 IGW，或没开 MapPublicIpOnLaunch","fix":"检查路由表 0.0.0.0/0 → IGW；子网属性开启公有 IP 自动分配"},
    {"sym":"私有子网实例无法下载包","cause":"没配 NAT 网关或路由没指向 NAT","fix":"在公有子网建 NAT，私有子网默认路由指向它"},
  ],
  "verify":"能画出：Internet → IGW → 公有子网(ELB) → 私有子网(EC2) → NAT 出网；说清两个 AZ 各放了什么。",
  "quiz":[
    {"q":"公有子网和私有子网最根本的区别是？","options":["IP 地址段大小","默认路由指向 IGW 还是 NAT","能不能建安全组","实例能不能开机"],"ans":1,"why":"路由表决定子网性质：指向 IGW 可直接公网，指向 NAT 只能经 NAT 出网。"},
    {"q":"要实现单 AZ 故障仍可对外服务，架构上应？","options":["所有实例放一个 AZ","跨 2 个 AZ 部署 ELB 与后端","只用私有子网","关闭 NAT"],"ans":1,"why":"跨 AZ 冗余是高可用的基本要求。"},
    {"q":"AWS 安全组是有状态还是无状态？","options":["无状态（同 NACL）","有状态：出站响应自动放行","只控制入站","只控制 ICMP"],"ans":1,"why":"安全组有状态：允许入站后，其返回流量自动放行；NACL 才是无状态。"},
  ]},
 {"t":"Lab 3.2 EC2 + User-Data 自动部署","goal":"启动一台开机自动装 httpd 并写首页的 EC2","env":"AWS Free Tier（无账号时先练 User-Data 脚本与 CLI 参数）",
  "why":"User-Data 是省赛样题（54.云计算.pdf）的核心考点：开机自动装环境、拉服务、起进程。",
  "theory":[
    {"h":"User-Data 原理","p":"User-Data 是实例首次启动时由 cloud-init 执行的脚本。适合做初始化安装与配置；注意它只在首次启动跑一次，修改后需重新部署或手动执行。日志在 /var/log/cloud-init-output.log。"},
    {"h":"安全组放行","p":"Web 服务放行 80（和 443）；SSH 放行 22，但生产上应限制来源 IP，不要对 0.0.0.0/0 全开 22。"},
  ],
  "steps":[
    {"c":"EC2 → 启动实例 → Amazon Linux 2/2023 → t2.micro","d":"选免费机型","out":"进入配置页"},
    {"c":"高级详情 → User data 粘贴脚本","d":"见下方脚本内容","out":"（保存到实例元数据）"},
    {"c":"#!/bin/bash -xe\nyum install -y httpd\necho 'Welcome to WSC' > /var/www/html/index.html\nsystemctl enable --now httpd","d":"User-Data：装 httpd、写首页、开机自启并启动","out":"（首次启动自动执行）"},
    {"c":"安全组放行 80 和 22","d":"Web 与 SSH 端口","out":"入站规则含 tcp/80、tcp/22"},
    {"c":"浏览器访问 Public IP","d":"验证网页返回","out":"显示 Welcome to WSC"},
  ],
  "pitfalls":[
    {"sym":"实例起来了但页面 404 / 打不开","cause":"httpd 没装上或没启动；User-Data 报错中断","fix":"看 /var/log/cloud-init-output.log；进实例 systemctl status httpd"},
    {"sym":"curl 超时","cause":"安全组没放行 80，或实例在私有子网无公网 IP","fix":"检查 SG 入站 80；确认公有子网 + 公网 IP"},
    {"sym":"User-Data 改了不生效","cause":"User-Data 只在首次启动执行一次","fix":"新建实例，或手动登录执行脚本验证"},
  ],
  "verify":"浏览器显示 Welcome to WSC；httpd 为 enabled(running)；cloud-init 日志无报错。",
  "quiz":[
    {"q":"User-Data 脚本在什么时候执行？","options":["每次重启都执行","实例首次启动时由 cloud-init 执行","手动登录后执行","卸载时执行"],"ans":1,"why":"cloud-init 只在首次初始化跑一次，这是常考易错点。"},
    {"q":"排查 User-Data 是否报错，先看哪个日志？","options":["/var/log/messages","/var/log/cloud-init-output.log","/var/log/nginx/access.log","dmesg 只看内核"],"ans":1,"why":"cloud-init-output.log 记录 User-Data 的标准输出与报错。"},
    {"q":"生产环境 SSH 端口 22 最合适的做法是？","options":["对 0.0.0.0/0 全开","限制为可信来源 IP 段","关闭所有出站","把 22 映射到公网裸奔"],"ans":1,"why":"最小权限原则：22 只对管理网段开放。"},
  ]},
 {"t":"Lab 3.3 负载均衡 + 自动伸缩（ALB + ASG）","goal":"建 Target Group、ALB、ASG，理解健康检查与弹性扩容","env":"AWS Free Tier（LocalStack 不支持 ELB/ASG，这两块只能背参数 + 看行为）",
  "why":"ELB+ASG 是省赛/国赛/世赛必考，也是 2019 样题明确要求完善的高可用架构。",
  "theory":[
    {"h":"ALB 工作链路","p":"ALB 监听 80 → 按规则转发到目标组(Target Group) → 目标组注册后端实例。健康检查按路径/间隔/阈值判断实例是否可接流量；不健康实例自动摘除。"},
    {"h":"ASG 弹性","p":"启动模板(Launch Template)定义实例镜像/类型/User-Data；ASG 设最小/期望/最大实例数和扩缩策略（如目标 CPU 70%）。CPU 升高时自动加实例，回落时减实例。"},
  ],
  "steps":[
    {"c":"创建 Launch Template","d":"复用 Lab 3.2 的 AMI 与 User-Data","out":"lt-xxx"},
    {"c":"创建 Target Group：HTTP 80，健康检查路径 /","d":"后端组，关联 VPC","out":"tg-xxx"},
    {"c":"创建 ALB：跨 2 个公有子网，监听 80","d":"面向互联网，绑定目标组","out":"ALB DNS 名"},
    {"c":"创建 ASG：min 2 max 4，目标 CPU 70%","d":"关联启动模板与目标组","out":"期望实例数 2"},
    {"c":"ab -n 1000 -c 50 http://<ALB-DNS>/","d":"本机压测，观察 CPU 与实例数变化","out":"高并发下实例从 2 增到 3-4"},
  ],
  "pitfalls":[
    {"sym":"ALB 返回 503","cause":"目标组无健康实例；健康检查路径不返回 200；后端 SG 没放行 ALB","fix":"核对健康检查路径返回 200；后端安全组放行来自 ALB 的流量；看目标组健康状态"},
    {"sym":"ASG 扩不起来","cause":"AMI/机型不可用、子网 IP 不足、配额限制、缺 IAM 实例配置文件","fix":"逐项查：启动模板、子网容量、Service Quotas、IAM Role"},
    {"sym":"502 / 504","cause":"502 后端应用崩或端口不对；504 后端超时或 SG 丢包","fix":"502 查应用与端口；504 查后端负载、SG、目标组超时设置"},
  ],
  "verify":"ALB DNS 能轮询到多台后端；目标组实例均 healthy；压测时 CloudWatch 可见 CPU 上升、实例数增加。",
  "quiz":[
    {"q":"ALB 返回 503，首先排查？","options":["域名备案","目标组里有没有健康实例、健康检查是否返回 200","显示器分辨率","时区设置"],"ans":1,"why":"503 表示没有可接流量的健康后端，先查目标组健康状态与健康检查。"},
    {"q":"ASG 中定义实例镜像、机型、User-Data 的是？","options":["目标组","启动模板(Launch Template)","ALB 监听器","NACL"],"ans":1,"why":"启动模板是 ASG 拉新实例的蓝本。"},
    {"q":"健康检查被摘除实例的标准是？","options":["实例磁盘大","连续不健康达到阈值；检查路径不返回成功状态码","实例名字长","CPU 为 0"],"ans":1,"why":"按健康检查间隔/不健康阈值累计失败后摘除，恢复后再加回。"},
  ]},
]},
# ------------------------------------------------------------
# 模块四 存储与数据库
# ------------------------------------------------------------
{"id":"m4","title":"模块四 · 存储与数据库","icon":"04","tag":"AWS","desc":"对象存储、共享文件存储、托管数据库，对应样题的 Memcached/EFS/Server 部署。","labs":[
 {"t":"Lab 4.1 S3 静态网站托管","goal":"用 S3 托管静态网页，理解公开访问与桶策略","env":"AWS Free Tier / Educate",
  "why":"S3 必考，也是最常见的泄露点（公开桶误开放）；样题的 Server/配置文件就放在对象存储。",
  "theory":[
    {"h":"对象存储概念","p":"S3 以桶(bucket)存对象(object)，桶名全球唯一。静态托管开启后有 Website Endpoint；公开读需要关闭 Block Public Access 并配桶策略/对象 ACL。注意：公开桶会被扫描利用，比赛按要求开放即可。"},
  ],
  "steps":[
    {"c":"S3 → 创建桶（桶名全局唯一）","d":"关闭 Block Public Access（按题目要求）","out":"bucket-xxx"},
    {"c":"上传 index.html","d":"放入静态首页","out":"对象列表可见"},
    {"c":"桶属性 → 静态网站托管 → 启用","d":"指定索引文档 index.html","out":"生成 Website Endpoint"},
    {"c":"桶策略粘贴 PublicRead 策略","d":"允许匿名读对象","out":"策略保存成功"},
    {"c":"访问 Website Endpoint","d":"验证网页","out":"浏览器显示你的网页"},
  ],
  "pitfalls":[
    {"sym":"AccessDenied","cause":"Block Public Access 未关，或桶策略/对象 ACL 没给读权限","fix":"关闭阻断公开访问；补桶策略；检查对象 ACL"},
    {"sym":"桶名创建失败","cause":"名字已被别人占用（全球唯一）","fix":"换带唯一前缀/后缀的名字"},
  ],
  "verify":"通过 Website Endpoint 能公开访问 index.html；理解哪些配置放开了公开读。",
  "quiz":[
    {"q":"S3 桶名的要求是？","options":["可重复","全球唯一","只能用数字","必须和账号同名"],"ans":1,"why":"S3 桶名在全球所有账号间唯一。"},
    {"q":"静态网站托管访问用的是？","options":["REST Endpoint","Website Endpoint","EC2 公网 IP","RDS 端点"],"ans":1,"why":"静态托管走专门的 Website Endpoint（支持索引/错误文档）。"},
  ]},
 {"t":"Lab 4.2 EFS 共享文件存储","goal":"两台实例挂载同一个 EFS，验证文件共享","env":"AWS Free Tier",
  "why":"样题要求用集中式文件系统管理 log；多实例共享存储是高频考点。",
  "theory":[
    {"h":"EFS 特点","p":"EFS 是 NFS 协议的共享文件系统，多台 EC2 可同时挂载，天然多 AZ。实例需装 nfs-utils，挂载点在各实例本地目录，写入对其他实例可见。"},
  ],
  "steps":[
    {"c":"EFS → 创建文件系统 → 在两个 AZ 建挂载目标","d":"多 AZ 冗余","out":"fs-xxx"},
    {"c":"EC2 安装 nfs-utils","d":"yum install -y nfs-utils","out":"安装完成"},
    {"c":"mount -t nfs4 -o nfsvers=4.1 fs-xxx.efs.<region>.amazonaws.com:/ /mnt/efs","d":"挂载到 /mnt/efs","out":"无报错即挂载成功"},
    {"c":"在 /mnt/efs 写文件，另一台 EC2 查看","d":"验证共享可见","out":"另一台能读到同一文件"},
  ],
  "pitfalls":[
    {"sym":"mount 报 connection timed out","cause":"安全组没放行 NFS(2049)，或子网/挂载目标不通","fix":"EFS 安全组放行 2049；确认实例与挂载目标同 VPC"},
    {"sym":"Unknown filesystem type nfs4","cause":"没装 nfs-utils","fix":"安装 nfs-utils 后再挂载"},
  ],
  "verify":"两台 EC2 挂载同一 EFS，在一台写文件另一台立即可见。",
  "quiz":[
    {"q":"EFS 基于什么协议？","options":["SMB","NFS","iSCSI","FTP"],"ans":1,"why":"EFS 是托管 NFS 文件系统。"},
    {"q":"多实例要共享同一批日志文件，最合适的存储是？","options":["本地磁盘","EFS 共享文件系统","实例临时存储","CloudWatch 日志"],"ans":1,"why":"EFS 支持多实例同时挂载读写同一文件系统。"},
  ]},
 {"t":"Lab 4.3 RDS 托管数据库","goal":"创建 MySQL RDS 并从 EC2 连接、建表验证","env":"AWS Free Tier",
  "why":"数据库是几乎所有应用的核心；RDS 的子网组、安全组、公开访问是排障重点。",
  "theory":[
    {"h":"RDS 关键配置","p":"RDS 需要 DB Subnet Group（跨多 AZ 选子网）；安全组放行 3306 且来源限定应用层；是否公开访问取决于架构。从 EC2 用 mysql 客户端连库，验证建表插数据。"},
  ],
  "steps":[
    {"c":"RDS → 创建数据库 → MySQL → t2.micro → 20GB","d":"免费层范围","out":"db-xxx 状态 Creating → Available"},
    {"c":"安全组放行 3306，来源为 EC2 的安全组","d":"最小权限，不开放 0.0.0.0/0","out":"入站规则 tcp/3306"},
    {"c":"EC2 安装 mysql 客户端并连接","d":"mysql -h xxx.rds.amazonaws.com -u admin -p","out":"进入 mysql 提示符"},
    {"c":"CREATE TABLE test (id INT);","d":"建表验证连通与权限","out":"Query OK"},
  ],
  "pitfalls":[
    {"sym":"连不上 RDS","cause":"安全组、DB 子网组未覆盖多 AZ、公开访问未开、参数组问题","fix":"按 SG → SubnetGroup → 公开访问 → 参数组顺序排查"},
    {"sym":"Access denied for user","cause":"账号/密码错，或没给库权限","fix":"核对凭据；GRANT 授权"},
  ],
  "verify":"能从 EC2 连上 RDS，建表并插入数据成功。",
  "quiz":[
    {"q":"RDS 高可用部署通常需要？","options":["单子网","DB 子网组跨多 AZ","关闭备份","只用临时存储"],"ans":1,"why":"子网组跨 AZ 才能做主备/多可用区部署。"},
    {"q":"RDS 安全组放行 3306 最安全的来源是？","options":["0.0.0.0/0","应用层 EC2 的安全组","所有私网","不限制"],"ans":1,"why":"限定到应用层 SG，遵循最小权限。"},
  ]},
]},
# ------------------------------------------------------------
# 模块五 AWS 真题实战与排障
# ------------------------------------------------------------
{"id":"m5","title":"模块五 · 真题实战与故障排除","icon":"05","tag":"实战","desc":"计时做真题，固化故障树，练到考场不慌。","labs":[
 {"t":"Lab 5.1 样题复刻：6 小时 AWS 全栈","goal":"按 2019 山东选拔样题复刻一套高可用架构","env":"AWS Free Tier / Educate + 计时器",
  "why":"把样题从读题到清理完整走一遍，练时间分配与操作顺序。",
  "theory":[
    {"h":"样题考点拆解","p":"样题要求：建高可用可扩展 VPC；部署 Server 到 EC2 并改配置起服务；上 ELB 与 Auto Scaling；并发超 5 排队，积压超限返回 503；命中 Memcached 缓存加分；用 EFS 集中管理 log。"},
  ],
  "steps":[
    {"c":"读题 10 分钟","d":"列出资源清单与命名要求","out":"一份操作清单"},
    {"c":"第 1 小时：VPC + 子网 + 路由 + SG","d":"打网络底子","out":"网络拓扑就绪"},
    {"c":"第 2 小时：EC2 + User-Data + Server","d":"装 memcached、拉 server 与 conf.toml、起服务","out":"实例返回 200"},
    {"c":"第 3 小时：ELB + ASG","d":"接目标组、跨 AZ、弹性策略","out":"ALB 轮询多实例"},
    {"c":"第 4 小时：Memcached + EFS","d":"缓存命中加分；EFS 挂日志目录","out":"重复请求更快；日志集中"},
    {"c":"第 5 小时：压测验证 200/503","d":"并发压测观察状态码","out":"正常 200，超限 503"},
    {"c":"第 6 小时：检查、截图、清理","d":"核对命名/标签，删除临时资源","out":"交付并清理"},
  ],
  "pitfalls":[
    {"sym":"并发上来全 503","cause":"后端实例不足或健康检查摘除","fix":"调 ASG 容量；检查目标组健康；确认单实例 5 并发的排队逻辑"},
    {"sym":"缓存没命中","cause":"Memcached 没装/没起，或 Server 配置未连接","fix":"User-Data 装并启动 memcached；核对 conf.toml 地址"},
  ],
  "verify":"每项按文档验证；总耗时 ≤ 6 小时；命名/标签符合题面；临时资源已清理。",
  "quiz":[
    {"q":"样题中命中缓存可额外得分，缓存组件是？","options":["Redis 客户端","Memcached","EFS","S3"],"ans":1,"why":"样题明确用 memcached 提高重复请求响应时间。"},
    {"q":"比赛完成后对临时资源应？","options":["保留不管","按要求清理临时资源（明确给分项）","重启所有实例","扩大磁盘"],"ans":1,"why":"工作组织与管理是给分项，清理资源体现规范。"},
  ]},
 {"t":"Lab 5.2 故障排除：10 条故障树口述训练","goal":"不看答案，按顺序口述每个现象的排查路径","env":"纯推理，不需要账号（每天随机抽 3 条）",
  "why":"世赛/省赛综合运维模块核心就是排障快。这条能力无账号也能练到满级。",
  "theory":[
    {"h":"排障总原则","p":"先分层：网络层(SG/NACL/路由) → 服务层(进程/监听/配置) → 应用层(日志/依赖) → 权限层(IAM)。按顺序查，不要跳步猜。"},
  ],
  "steps":[
    {"c":"实例连不上/超时","d":"排查顺序：SG 入站 → 路由表 0.0.0.0/0 → NACL → 公网IP/NAT → OS 防火墙","out":"能脱口而出顺序"},
    {"c":"拒绝连接","d":"服务起没起 → 监听 127.0.0.1 还是 0.0.0.0 → SG 端口","out":"能定位是服务还是网络"},
    {"c":"ALB 503 / 502 / 504","d":"503 健康实例；502 后端崩/端口；504 超时/SG","out":"区分三类错误根因"},
    {"c":"ASG 扩不起来","d":"AMI/机型 → 子网容量 → 配额 → IAM 实例配置文件 → 策略触发","out":"逐项可查"},
    {"c":"RDS 连不上","d":"SG → DB 子网组 → 公开访问 → 参数组","out":"说清顺序"},
  ],
  "pitfalls":[],
  "verify":"随机抽 3 条，每条 2 分钟内口述出完整排查顺序与对应配置点。",
  "quiz":[
    {"q":"实例超时(不是拒绝连接)，最先查网络哪一项？","options":["应用代码","安全组入站规则","磁盘空间","主机名"],"ans":1,"why":"超时多为网络层丢包/不通，先查 SG、路由、NACL。"},
    {"q":"ALB 502 最常见的根因是？","options":["后端应用崩溃或端口不对","域名太长","AZ 名字重复","对象存储满"],"ans":0,"why":"502 表示网关收到后端非法响应/后端不可达，查应用与端口。"},
  ]},
 {"t":"Lab 5.3 文档查速训练","goal":"限时在官方文档找到正确参数/限制/报错原因","env":"浏览器 + docs.aws.amazon.com 书签",
  "why":"云计算是允许联网查文档的赛项，30 秒内找到参数本身就是考点，且无需账号。",
  "theory":[
    {"h":"训练方法","p":"给需求限时找 CLI 参数名；给限制问题找 Quotas 页；给报错原文找原因。先练熟文档站内置搜索，比通用搜索引擎快。"},
  ],
  "steps":[
    {"c":"找参数：跨 2 AZ 的 ALB，健康检查路径 /health，间隔 15 秒","d":"限时 60 秒在文档定位参数","out":"找到健康检查相关 CLI/控制台参数"},
    {"c":"找限制：同区域 VPC 配额、ALB 健康检查最小间隔","d":"30 秒内到官方 Quotas 页","out":"读到官方数值"},
    {"c":"找排错：给一条报错原文","d":"2 分钟内定位原因","out":"找到官方解释与处置"},
  ],
  "pitfalls":[],
  "verify":"每天 20 题；参数类 60 秒内找到，限制类 30 秒内找到。",
  "quiz":[
    {"q":"赛场上允许联网时，找官方参数最快的入口是？","options":["第三方博客","官方文档站内置搜索","群聊问人","翻旧笔记"],"ans":1,"why":"官方文档权威且内置搜索快，参数以官方为准。"},
  ]},
]},
# ============================================================
# 以下为教育口省赛「云计算应用」三模块（私有云 / 容器云 / 智能云）
# ============================================================
# ------------------------------------------------------------
# 模块六 私有云 OpenStack + Ceph（省赛模块一，40 分）
# ------------------------------------------------------------
{"id":"m6","title":"模块六 · 私有云 OpenStack + Ceph","icon":"06","tag":"省赛·私有云","desc":"openEuler/OpenStack 全栈、运维排障、对接 Ceph。运维占 20 分，比部署更重。","labs":[
 {"t":"Lab 6.1 OpenStack 全栈部署顺序与验证","goal":"记住服务安装次序，会用 openstack 命令验证各服务存活","env":"openEuler 虚拟机 4 核 8G（勿在 WSL2 装）；或 DevStack 快速体验",
  "why":"装错次序会连环报错；装完必须用命令证明每个服务活着，而不是看页面能开。",
  "theory":[
    {"h":"安装次序（依赖链）","p":"主机准备(hostname/hosts/防火墙/SELinux/时间同步) → MariaDB → RabbitMQ → Keystone(认证) → Glance(镜像) → Nova(计算) → Neutron(网络) → Cinder(块存储) → Swift(对象) → Horizon(面板)。"},
    {"h":"必背验证命令","p":"source 环境变量后：openstack token issue 验 Keystone；service list / endpoint list 看注册；image list 验 Glance；compute service list 验 Nova；network agent list 验 Neutron（agent 全 UP 才算通）；volume service list 验 Cinder。"},
  ],
  "steps":[
    {"c":"source /etc/kolla/admin-openrc.sh   # 或 source ~/devstack/openrc admin admin","d":"加载管理员环境变量","out":"（无报错）"},
    {"c":"openstack token issue","d":"验证 Keystone 认证是否活","out":"输出 token 与 expires_at"},
    {"c":"openstack service list && openstack endpoint list","d":"查看所有注册服务与端点","out":"列出 keystone/glance/nova/neutron/cinder 等"},
    {"c":"openstack image list","d":"验证 Glance 镜像服务","out":"列出已有镜像或空列表"},
    {"c":"openstack network agent list","d":"关键：看 dhcp/l3/metadata agent 是否全 UP","out":"所有 agent 状态为 Up"},
  ],
  "pitfalls":[
    {"sym":"token issue 报 401","cause":"Keystone 库没建好 / fernet key 权限不对","fix":"看 /var/log/keystone/keystone.log；重建凭据与密钥"},
    {"sym":"Nova 实例起不来 No valid host","cause":"compute 节点没注册或资源不足","fix":"openstack compute service list 看 state；检查内存/磁盘"},
    {"sym":"实例 Pending，Unable to establish connection","cause":"RabbitMQ 用户/密码不对","fix":"rabbitmqctl list_users 核对；改 nova/neutron 配置"},
    {"sym":"实例拿不到 IP","cause":"DHCP agent 没起","fix":"network agent list 查 dhcp agent；重启对应 agent"},
  ],
  "verify":"token issue 成功；network agent list 全部 Up；compute/volume service 状态正常。",
  "quiz":[
    {"q":"OpenStack 各服务的认证前提是先装好哪个？","options":["Nova","Keystone","Horizon","Cinder"],"ans":1,"why":"Keystone 是统一认证，其他服务都依赖它注册端点与鉴权。"},
    {"q":"判断 Neutron 网络是否真正打通，最关键的命令是？","options":["openstack image list","openstack network agent list","openstack volume list","openstack flavor list"],"ans":1,"why":"dhcp/l3/metadata agent 全 Up 才说明网络代理正常。"},
    {"q":"实例拿不到 IP，优先怀疑？","options":["DHCP agent 没起","镜像太大","面板没开","时间同步"],"ans":0,"why":"DHCP agent 负责给实例分配地址，没起则无 IP。"},
  ]},
 {"t":"Lab 6.2 私有云运维：命名空间 / 镜像 / 缓存","goal":"会进网络命名空间排障、镜像共享压缩、Nova 缓存清理","env":"已部署的 OpenStack 环境",
  "why":"任务 2 运维占 20 分：网络命名空间、镜像共享压缩、缓存清理都是高频考点。",
  "theory":[
    {"h":"网络命名空间","p":"每个 router/dhcp 在独立 netns 里。实例不通时，进 qrouter-<uuid> ping 是最快分界：命名空间能通而实例不通 → 实例侧问题；命名空间都不通 → 网络侧问题。"},
    {"h":"镜像共享与压缩","p":"image set --shared 共享给项目；image add project 授权；目标项目 image set --accept 接受。qcow2 用 qemu-img convert -c 或 virt-sparsify 稀疏化压缩；qemu-img info 看真实占用 vs 虚拟大小。"},
  ],
  "steps":[
    {"c":"ip netns list","d":"列出所有 router/dhcp 命名空间","out":"qrouter-xxx / qdhcp-xxx"},
    {"c":"ip netns exec qrouter-<uuid> ip route && ping -c 3 8.8.8.8","d":"进路由命名空间看路由并测外网","out":"路由存在；ping 通"},
    {"c":"openstack image set --shared <id> && openstack image add project <id> <proj>","d":"把镜像共享给另一项目","out":"成员已添加"},
    {"c":"qemu-img convert -O qcow2 -c in.qcow2 out.qcow2","d":"压缩稀疏化镜像","out":"out.qcow2 体积更小"},
    {"c":"nova-manage db archive_deleted_rows --max_rows 1000","d":"清理已删除实例残留（磁盘满了怎么救）","out":"归档行数统计"},
  ],
  "pitfalls":[
    {"sym":"ping 不通外网但命名空间内路由正常","cause":"l3 agent / 外部网桥 / NAT 未配","fix":"ip netns 看命名空间；iptables -t nat -L 查 NAT 规则"},
    {"sym":"镜像共享后目标项目看不到","cause":"目标项目没执行 accept 接受","fix":"image member list 核对；目标项目 image set --accept"},
  ],
  "verify":"能进命名空间分界排障；镜像可跨项目共享；能压缩镜像并说明体积变化；会清理残留。",
  "quiz":[
    {"q":"实例不通，先进 qrouter 命名空间 ping，目的是？","options":["升级内核","判断问题在实例侧还是网络侧","备份数据","改密码"],"ans":1,"why":"命名空间通而实例不通是实例侧，否则是网络侧，用于快速分界。"},
    {"q":"压缩 qcow2 镜像、回收稀疏空间用？","options":["qemu-img convert -c / virt-sparsify","openstack image delete","nova reboot","ip netns exec"],"ans":0,"why":"convert -c 与 sparsify 做压缩/稀疏化。"},
  ]},
 {"t":"Lab 6.3 Glance/Nova/Cinder 对接 Ceph","goal":"理解 RBD 对接原理，记住三处配置与密钥注入步骤","env":"OpenStack + Ceph 测试环境（无环境时先背配置与验收命令）",
  "why":"这是难点也是拿分点：对接后镜像/卷存 RBD 块设备，实现共享存储与高可用。",
  "theory":[
    {"h":"对接原理","p":"OpenStack 默认存本地文件系统；对接 Ceph 后改为存 RBD 块设备。Ceph 先建 images/volumes/vms 池并初始化 rbd，建 glance/cinder 用户授权；Glance、Cinder、Nova 三处配置指向对应池与用户；libvirt 侧需注入 ceph 密钥 uuid。"},
  ],
  "steps":[
    {"c":"ceph osd pool create images 64 && rbd pool init images","d":"建镜像池并初始化（volumes/vms 同理）","out":"pool 创建/初始化成功"},
    {"c":"ceph auth get-or-create client.glance mon 'allow r' osd 'allow rwx pool=images' -o /etc/ceph/ceph.client.glance.keyring","d":"建 glance 用户并授权","out":"keyring 生成"},
    {"c":"Glance 配置 glance_store: stores=rbd, default_store=rbd, rbd_store_pool=images, rbd_store_user=glance","d":"改 /etc/glance/glance-api.conf","out":"保存后重启 glance-api"},
    {"c":"Cinder 配置 [ceph] volume_driver=rbd.RBDDriver, rbd_pool=volumes, rbd_user=cinder","d":"改 /etc/cinder/cinder.conf","out":"保存后重启 cinder-volume"},
    {"c":"libvirt 注入密钥：virsh secret-define secret.xml && virsh secret-set-value --secret <uuid> --base64 $(ceph auth get-key client.cinder)","d":"很多人卡在这一步：把 cinder 密钥注入 libvirt","out":"secret 定义/设置成功"},
    {"c":"rbd -p images ls && rbd -p volumes ls","d":"验收：镜像和卷应出现在对应 RBD 池","out":"能看到镜像块与卷块"},
  ],
  "pitfalls":[
    {"sym":"实例启动报 secret 找不到","cause":"libvirt 密钥 uuid 与 cinder 配置不一致，或没注入","fix":"核对 nova/cinder 里 rbd_secret_uuid；重跑 secret-define/set-value"},
    {"sym":"Cinder 卷创建失败","cause":"池/用户权限或 keyring 不对","fix":"检查 ceph auth 授权；cinder-volume 日志；keyring 权限"},
  ],
  "verify":"创建镜像后 rbd -p images ls 可见；建卷后 rbd -p volumes ls 可见；libvirt 密钥已注入。",
  "quiz":[
    {"q":"对接 Ceph 后，Glance 镜像默认存到哪个 RBD 池？","options":["volumes","images","vms","backups"],"ans":1,"why":"images 池给镜像，volumes 给块卷，vms 给 Nova 虚拟机盘。"},
    {"q":"libvirt 使用 Ceph RBD 前必须完成哪一步？","options":["关闭防火墙","注入 ceph 密钥(secret uuid)","扩容磁盘","改主机名"],"ans":1,"why":"libvirt 通过 secret 持有 ceph 认证密钥，缺这步无法访问 RBD。"},
  ]},
]},
# ------------------------------------------------------------
# 模块七 容器云 Kubernetes + Istio + CI/CD（省赛模块二，30 分）
# ------------------------------------------------------------
{"id":"m7","title":"模块七 · 容器云 K8s + Istio + CI/CD","icon":"07","tag":"省赛·容器云","desc":"K8s 资源手写、Istio 灰度、Harbor、GitLab Runner 流水线、K8s Python 客户端。","labs":[
 {"t":"Lab 7.1 K8s 核心资源手写 YAML","goal":"会写 Deployment/Service/Ingress/ConfigMap/Secret/HPA","env":"minikube / kind（本地零成本，操作与真 K8s 一致）",
  "why":"省赛容器云基础；30 分钟内部署完整应用栈是硬指标。",
  "theory":[
    {"h":"核心对象关系","p":"Deployment 管理 Pod 副本与滚动更新；Service 为一组 Pod 提供稳定访问入口(ClusterIP/NodePort/LoadBalancer)；Ingress 七层路由；ConfigMap/Secret 放配置与敏感信息；HPA 按指标自动扩缩副本。"},
  ],
  "steps":[
    {"c":"kubectl get nodes","d":"确认集群就绪","out":"节点 Ready"},
    {"c":"写 Deployment：replicas 3，容器 nginx:alpine，labels app=web","d":"声明副本数与标签","out":"deployment.apps/web created"},
    {"c":"kubectl expose deployment web --port=80 --name=web-svc","d":"建 Service 暴露端口","out":"service/web-svc created"},
    {"c":"kubectl create configmap app-conf --from-env-file=./conf","d":"挂配置","out":"configmap/app-conf created"},
    {"c":"kubectl autoscale deployment web --min=2 --max=5 --cpu-percent=70","d":"建 HPA 目标 CPU 70%","out":"horizontalpodautoscaler/web autoscaled"},
    {"c":"kubectl get deploy,svc,ingress,hpa -o wide","d":"一次性核对所有资源","out":"各资源状态正常"},
  ],
  "pitfalls":[
    {"sym":"Pod 一直 Pending","cause":"资源不足 / 缺少节点选择 / 镜像拉不下来","fix":"kubectl describe pod 看事件；查镜像、资源、污点容忍"},
    {"sym":"Service 无后端端点","cause":"selector 与 Pod labels 不匹配","fix":"核对 Service selector 与 Pod 标签完全一致"},
  ],
  "verify":"3 副本运行；Service 有 Endpoints；HPA 已建立；资源全部可手写 YAML 复现。",
  "quiz":[
    {"q":"Service 访问不到 Pod，最常见的配置错误是？","options":["selector 与 Pod 标签不匹配","副本数太少","镜像名太长","命名空间默认"],"ans":0,"why":"Service 靠 label selector 选后端，标签不一致就没有 Endpoints。"},
    {"q":"按 CPU 利用率自动扩缩副本用？","options":["Deployment","HPA","ConfigMap","Secret"],"ans":1,"why":"HPA(HorizontalPodAutoscaler) 按指标扩缩 Pod 副本。"},
  ]},
 {"t":"Lab 7.2 Istio 灰度发布 90/10","goal":"装 Istio、按子集分流，用循环 curl 验证流量比例","env":"minikube + istioctl",
  "why":"Istio 灰度是 15 分运维里的核心，最容易拿分也最容易翻车。",
  "theory":[
    {"h":"灰度原理","p":"DestinationRule 把同一服务按 version 标签分成 v1/v2 子集；VirtualService 的 route 按 weight 分流。前提：Deployment 必须打 version 标签，否则子集匹配不到，流量全 503。"},
  ],
  "steps":[
    {"c":"istioctl install --set profile=demo -y && kubectl label namespace default istio-injection=enabled","d":"安装 Istio 并给命名空间开 sidecar 注入","out":"istio 组件就绪；namespace 已打标"},
    {"c":"kubectl create deployment app-v1 --image=myapp:1.0 ; kubectl create deployment app-v2 --image=myapp:2.0","d":"部署两个版本（务必打 version 标签）","out":"两个 deployment 运行"},
    {"c":"apply DestinationRule：subsets v1/v2 按 labels version","d":"定义子集","out":"destinationrule/app created"},
    {"c":"apply VirtualService：v1 weight 90，v2 weight 10","d":"90/10 灰度","out":"virtualservice/app created"},
    {"c":"for i in $(seq 1 20); do curl -s http://app/version; done | sort | uniq -c","d":"循环 20 次统计版本比例","out":"约 18 次 v1、2 次 v2"},
  ],
  "pitfalls":[
    {"sym":"流量全 503","cause":"忘了给 Deployment 打 version 标签，子集匹配不到","fix":"补 labels version: v1/v2；rollout restart"},
    {"sym":"sidecar 没注入","cause":"开注入前已建 Pod，或命名空间没打标","fix":"打 istio-injection 标签后 rollout restart 重新注入"},
  ],
  "verify":"循环 curl 比例约 90/10；DestinationRule 子集与 VirtualService 权重配置正确。",
  "quiz":[
    {"q":"Istio 灰度按版本分流，先要用哪个资源定义子集？","options":["VirtualService","DestinationRule","Ingress","NetworkPolicy"],"ans":1,"why":"DestinationRule 定义 subsets，VirtualService 负责权重路由。"},
    {"q":"灰度流量全 503，最常漏做的是？","options":["给 Deployment 打 version 标签","扩副本","改端口","加磁盘"],"ans":0,"why":"子集靠 version 标签匹配后端，标签缺失则无可用子集。"},
  ]},
 {"t":"Lab 7.3 GitLab CI/CD 流水线 + Runner","goal":"理解 build/test/deploy 三阶段，记住 dind 必须 privileged","env":"docker-compose 起 GitLab CE + Runner（吃内存，单独开）",
  "why":"CI/CD 是容器云运维大头；Runner 注册与 dind 权限是翻车点。",
  "theory":[
    {"h":"流水线结构","p":".gitlab-ci.yml 分 stages：build(登录仓库→构建→推送镜像) → test(跑测试) → deploy(kubectl set image 滚动更新)。Runner 用 docker executor 时，dind 必须 --docker-privileged，否则构建失败。"},
  ],
  "steps":[
    {"c":"gitlab-runner register --url http://<gitlab> --registration-token <token> --executor docker --docker-image docker:24 --docker-privileged","d":"注册 Runner，dind 必须 privileged","out":"Runner 注册成功并在线"},
    {"c":"写 .gitlab-ci.yml：stages [build,test,deploy]","d":"定义三阶段","out":"文件入库"},
    {"c":"build 阶段：docker login → build -t $IMAGE → push","d":"构建并推送镜像","out":"镜像进仓库"},
    {"c":"deploy 阶段：kubectl set image deployment/app app=$IMAGE && kubectl rollout status","d":"滚动部署并等待就绪","out":"deployment 更新完成"},
  ],
  "pitfalls":[
    {"sym":"build 阶段在 dind 里构建失败","cause":"Runner 没加 --docker-privileged","fix":"重新注册 Runner 加 privileged；或用 docker:24-dind service"},
    {"sym":"deploy 阶段连不上 K8s","cause":"Runner 环境缺 kubeconfig / 证书","fix":"在 CI 变量注入 kubeconfig 或用集群内 ServiceAccount"},
  ],
  "verify":"提交 main 后流水线三阶段全绿；部署后 K8s 镜像版本滚动更新。",
  "quiz":[
    {"q":"docker-in-docker 构建镜像时，Runner 必须加？","options":["--docker-privileged","--docker-cpu=1","--no-cache","--restart=always"],"ans":0,"why":"dind 需要特权模式，否则无法在容器内操作 Docker 守护进程。"},
    {"q":"流水线把新镜像部署到 K8s 的命令是？","options":["kubectl apply -f old.yaml","kubectl set image deployment/... 并 rollout status","docker commit","git push"],"ans":1,"why":"set image 改镜像标签，rollout status 等待滚动更新完成。"},
  ]},
 {"t":"Lab 7.4 K8s Python 客户端","goal":"用 SDK 列 Pod、扩副本、建 Service","env":"本机 Python + kubernetes 包",
  "why":"运维开发 5 分：能用 API/SDK 管理 Service/Pod 就是得分点。",
  "theory":[
    {"h":"客户端用法","p":"load_kube_config() 读本机 kubeconfig；CoreV1Api 管 Pod/Service，AppsV1Api 管 Deployment。扩缩容 patch deployment scale；建 Service 构造 V1Service 对象。"},
  ],
  "steps":[
    {"c":"pip install kubernetes","d":"装 SDK","out":"安装完成"},
    {"c":"config.load_kube_config(); v1=client.CoreV1Api()","d":"加载配置并拿核心 API 句柄","out":"（无报错）"},
    {"c":"for pod in v1.list_pod_for_all_namespaces().items: print(...)","d":"列出所有命名空间 Pod","out":"打印命名空间/名称/状态"},
    {"c":"apps.patch_namespaced_deployment_scale(name='app', namespace='default', body={'spec':{'replicas':5}})","d":"扩到 5 副本","out":"scale 更新成功"},
  ],
  "pitfalls":[
    {"sym":"ConfigLoader 异常","cause":"本机无 kubeconfig 或 KUBECONFIG 未设","fix":"确认 ~/.kube/config 存在；集群内用 load_incluster_config"},
  ],
  "verify":"脚本能列出 Pod 并把 Deployment 副本数改成 5。",
  "quiz":[
    {"q":"脚本在 Pod 内部访问 K8s API 用哪个配置加载？","options":["load_kube_config()","load_incluster_config()","load_env()","load_file()"],"ans":1,"why":"集群内用 ServiceAccount 凭据，load_incluster_config。"},
  ]},
]},
# ------------------------------------------------------------
# 模块八 智能云 KubeEdge + ollama + Gradio（省赛模块三，30 分）
# ------------------------------------------------------------
{"id":"m8","title":"模块八 · 智能云 KubeEdge + ollama + Gradio","icon":"08","tag":"省赛·智能云","desc":"边缘节点下发应用、本地大模型服务、Gradio 智能体。资料最少，最容易拉开差距。","labs":[
 {"t":"Lab 8.1 KubeEdge 云端与边缘节点","goal":"装 CloudCore/EdgeCore，把边缘应用调度到边缘节点","env":"K8s 集群 + keadm",
  "why":"边缘计算 10 分：节点亲和 + 容忍污点是调度到边缘的关键。",
  "theory":[
    {"h":"架构","p":"CloudCore 跑在云端 K8s，EdgeCore 在边缘节点。keadm init 装云端，keadm gettoken 拿令牌，边缘 keadm join 加入。边缘节点带 edge 污点，应用必须 nodeSelector + tolerations 才能调度上去。"},
  ],
  "steps":[
    {"c":"keadm init --advertise-address=<云端IP> --kubeedge-version=1.16.0","d":"云端初始化 CloudCore","out":"cloudcore 运行中"},
    {"c":"keadm gettoken","d":"拿加入令牌","out":"一串 token"},
    {"c":"keadm join --cloudcore-ipport=<IP>:10000 --token=<token>","d":"边缘节点加入","out":"edgecore 就绪"},
    {"c":"kubectl get nodes && kubectl get pods -n kubeedge","d":"验证边缘节点出现、cloudcore 运行","out":"节点带 edge 角色"},
    {"c":"apply 边缘应用：nodeSelector edge 角色 + tolerations 容忍 edge 污点","d":"把 Pod 调度到边缘节点","out":"Pod 跑在边缘节点"},
  ],
  "pitfalls":[
    {"sym":"边缘 Pod 一直 Pending","cause":"没加 toleration，被 edge 污点挡下","fix":"补 tolerations 容忍 node-role.kubernetes.io/edge 污点"},
    {"sym":"EdgeCore 连不上 CloudCore","cause":"10000 端口不通 / token 过期","fix":"查网络与防火墙；重新 gettoken 再 join"},
  ],
  "verify":"边缘节点 Ready；带容忍与亲和的应用成功跑在边缘节点。",
  "quiz":[
    {"q":"要把 Pod 调度到带污点的边缘节点，必须配置？","options":["nodeSelector + tolerations","imagePullPolicy","resources.limits","replicas"],"ans":0,"why":"节点选择指定 edge 角色，容忍度绕过 edge 污点。"},
  ]},
 {"t":"Lab 8.2 ollama 本地导入与调用模型","goal":"装 ollama、拉/导模型、用命令和 API 验证","env":"本机即可（按内存选 1.5b/7b）",
  "why":"AI 大模型服务 10 分：重点是接口打通、模型可用，不追求生成质量。",
  "theory":[
    {"h":"两种导入方式","p":"有网直接 ollama pull；无网用本地 GGUF 写 Modelfile（FROM ./xxx.gguf）再 ollama create。API 走 /api/generate 或 /api/chat，默认端口 11434。"},
  ],
  "steps":[
    {"c":"ollama serve &","d":"启动服务","out":"服务监听 11434"},
    {"c":"ollama pull qwen2.5:1.5b","d":"拉小模型（约 1GB，考试够用）","out":"pull 完成"},
    {"c":"ollama run qwen2.5:1.5b '你好，请一句话介绍云计算'","d":"命令行验证对话","out":"模型回答"},
    {"c":"curl http://localhost:11434/api/chat -d '{\"model\":\"qwen2.5:1.5b\",\"messages\":[{\"role\":\"user\",\"content\":\"什么是 Kubernetes？\"}],\"stream\":false}'","d":"API 调用验证接口","out":"JSON 返回 message.content"},
  ],
  "pitfalls":[
    {"sym":"pull 超时/慢","cause":"网络或镜像源问题","fix":"换小模型 1.5b；或离线用 Modelfile 导入 GGUF"},
    {"sym":"API 连接拒绝","cause":"ollama serve 没起","fix":"后台启动 ollama serve；确认 11434 端口"},
  ],
  "verify":"ollama list 可见模型；命令行可问答；/api/chat 返回正常 JSON。",
  "quiz":[
    {"q":"离线场景导入本地 GGUF 模型，用什么命令？","options":["ollama pull","写 Modelfile 后 ollama create","docker load","kubectl apply"],"ans":1,"why":"Modelfile 的 FROM 指定本地 gguf，create 注册成 ollama 模型。"},
    {"q":"ollama 默认 API 端口是？","options":["8080","11434","3306","5432"],"ans":1,"why":"ollama 默认监听 11434。"},
  ]},
 {"t":"Lab 8.3 Gradio 智能体应用","goal":"接 ollama 接口做一个可多轮对话的 Gradio 界面","env":"本机 Python：pip install gradio requests",
  "why":"智能体开发 10 分，最容易拿满分：界面可用 + 多轮记忆 + 接对接口即可。",
  "theory":[
    {"h":"实现要点","p":"用 gr.ChatInterface 接聊天函数；history 拼接成 messages 数组带上下文；POST ollama /api/chat；加分项：工具调用、文件上传、流式输出、系统提示词可调。"},
  ],
  "steps":[
    {"c":"pip install gradio requests","d":"装依赖","out":"安装完成"},
    {"c":"写 app.py：chat() 拼 system+history+新消息，POST /api/chat，返回 content","d":"核心对话逻辑","out":"app.py 就绪"},
    {"c":"gr.ChatInterface(fn=chat, additional_inputs=[系统提示词框], title='云运维智能助手')","d":"搭界面","out":"界面定义完成"},
    {"c":"python app.py → 浏览器打开 http://localhost:7860","d":"启动并验证问答","out":"可多轮对话"},
  ],
  "pitfalls":[
    {"sym":"界面能开但回答报错","cause":"模型名/接口地址不对，或 ollama 没起","fix":"核对 model 名与 11434；先 curl 测 API"},
    {"sym":"多轮丢失上下文","cause":"没把 history 传入 messages","fix":"按 history 逐条补 user/assistant 消息"},
  ],
  "verify":"浏览器打开 7860，能连续多轮问答；系统提示词可调整；代码可复现。",
  "quiz":[
    {"q":"Gradio 多轮对话保留上下文，关键是？","options":["每次只发最新一条","把 history 拼成 messages 历史上下文","刷新页面","关闭流式"],"ans":1,"why":"把历史 user/assistant 消息一起发给模型才有上下文。"},
    {"q":"让智能体能调用工具（如查 Pod 状态）属于什么加分项？","options":["工具调用","换皮肤","加背景乐","压缩模型"],"ans":0,"why":"工具调用(Function/Tool Calling)是体现智能体能力的加分点。"},
  ]},
]},
]

# ============================================================
# 渲染
# ============================================================
def esc(s):
    return html.escape(str(s), quote=True)

def render_steps(steps):
    out = []
    for i, s in enumerate(steps):
        block = f'<div class="step"><span class="sn">{i+1}</span><div>'
        block += f'<button class="cp" onclick="cp(this)">复制</button><code>{esc(s["c"])}</code>'
        block += f'<p>{esc(s["d"])}</p>'
        if s.get("out"):
            block += f'<pre class="out">预期输出：{esc(s["out"])}</pre>'
        block += '</div></div>'
        out.append(block)
    return ''.join(out)

def render_pitfalls(pits):
    if not pits:
        return ''
    rows = ''.join(
        f'<tr><td>{esc(p["sym"])}</td><td>{esc(p["cause"])}</td><td>{esc(p["fix"])}</td></tr>'
        for p in pits)
    return ('<h4>⚠️ 踩坑排查表</h4><div class="tw"><table>'
            '<tr><th>现象</th><th>原因</th><th>解决</th></tr>' + rows + '</table></div>')

def render_theory(ths):
    if not ths:
        return ''
    return '<div class="theory">' + ''.join(
        f'<h5>{esc(t["h"])}</h5><p>{esc(t["p"])}</p>' for t in ths) + '</div>'

def render_quiz(quiz, lab_idx):
    if not quiz:
        return ''
    items = []
    for qi, q in enumerate(quiz):
        opts = []
        for oi, opt in enumerate(q["options"]):
            opts.append(
                f'<label class="opt"><input type="radio" name="q{lab_idx}-{qi}" data-ans="{q["ans"]}" data-why="{esc(q["why"])}" value="{oi}">'
                f'<span>{esc(opt)}</span></label>')
        items.append(
            f'<div class="quiz"><p class="qq">{qi+1}. {esc(q["q"])}</p><div class="opts">{"".join(opts)}</div>'
            f'<div class="qa" hidden></div></div>')
    return '<h4>📝 自测（选完自动批改）</h4>' + ''.join(items)

def render_lab(l, mi, li):
    theory = render_theory(l.get("theory", []))
    steps = render_steps(l.get("steps", []))
    pits = render_pitfalls(l.get("pitfalls", []))
    quiz = render_quiz(l.get("quiz", []), f"{mi}-{li}")
    return f'''<details class="lab" data-lab>
<summary><b>{esc(l["t"])}</b><small>{esc(l["goal"])}</small></summary>
<div class="labbody">
<div class="lead">🎯 {esc(l["why"])}</div>
{theory}
<div class="meta">🧰 环境：{esc(l["env"])}</div>
<h4>步骤（逐条敲，不要跳）</h4>{steps}
{pits}
<div class="verify"><b>✅ 验收标准</b><p>{esc(l["verify"])}</p></div>
{quiz}
<label class="done"><input type="checkbox" class="done-cb"> 我已完成这个实验（含自测全对）</label>
</div></details>'''

def render_modules():
    mods, nav = [], []
    for mi, m in enumerate(MODULES):
        labs = ''.join(render_lab(l, mi, li) for li, l in enumerate(m["labs"]))
        mods.append(f'''<section class="mod" id="{m["id"]}">
<h2><span class="mi">{esc(m["icon"])}</span>{esc(m["title"])}<em class="tag">{esc(m["tag"])}</em></h2>
<p class="mdesc">{esc(m["desc"])}</p>{labs}</section>''')
        nav.append(f'<button class="mb" onclick="go(\'{m["id"]}\')">{esc(m["icon"])} {esc(m["title"].split(" · ")[-1])}</button>')
    return ''.join(mods), ''.join(nav)

MODS, MODNAV = render_modules()

TPL = r'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>实战课程 · 零基础真能学会</title><style>
:root{--bg:#0f1115;--s:#171a21;--s2:#1e222b;--b:#2a2f3a;--t:#e8e5de;--m:#8b93a1;--a:#e8a33d;--a2:#4fb0a5;--ok:#58c98b;--bad:#e06c6c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:14px/1.7 "PingFang SC","Microsoft YaHei",sans-serif}
header{padding:16px 30px;border-bottom:1px solid var(--b);display:flex;align-items:center;gap:16px;position:sticky;top:0;background:var(--bg);z-index:3}
header h1{font:700 19px "Noto Serif SC",serif;margin:0;color:var(--a)}header small{color:var(--m)}
.bar{flex:1;height:7px;background:var(--s2);border-radius:4px;overflow:hidden;max-width:220px}.bar i{display:block;height:100%;background:var(--a2);width:0;transition:width .3s}
.wrap{max-width:960px;margin:0 auto;padding:30px 24px 90px}
.hero{background:var(--s);border:1px solid var(--b);border-left:4px solid var(--a);border-radius:10px;padding:26px 28px;margin-bottom:24px}
.hero h2{font:700 26px "Noto Serif SC",serif;margin:0 0 10px}.hero p{color:var(--m);margin:0 0 8px}
.route{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px;font-size:12px;color:var(--m)}
.route b{color:var(--a2)}
.mods{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:28px}.mb{background:var(--s);border:1px solid var(--b);color:var(--t);padding:8px 13px;border-radius:7px;cursor:pointer;font-size:12px}.mb:hover{border-color:var(--a)}
.mod{margin-bottom:42px;scroll-margin-top:70px}.mod h2{font:700 21px "Noto Serif SC",serif;border-bottom:1px solid var(--b);padding-bottom:10px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.mi{font:700 15px "IBM Plex Mono",monospace;color:var(--a);border:1px solid var(--a);border-radius:6px;padding:2px 8px}
.tag{font:400 11px;color:var(--a2);border:1px solid var(--a2);border-radius:6px;padding:1px 8px}.mdesc{color:var(--m);font-size:13px}
.lab{background:var(--s);border:1px solid var(--b);border-radius:9px;margin:10px 0;padding:14px 18px}
.lab summary{cursor:pointer;font-size:14px}.lab summary b{color:var(--a2)}.lab summary small{display:block;color:var(--m);font-size:12px;font-weight:400}
.labbody{padding-top:12px;border-top:1px solid var(--b);margin-top:12px}.lead{color:var(--m);font-size:13px}
.theory{background:var(--s2);border-radius:8px;padding:12px 16px;margin:12px 0}.theory h5{margin:8px 0 4px;color:var(--a);font-size:13px}.theory p{margin:4px 0;color:var(--t);font-size:13px}
.meta{background:var(--s2);padding:8px 12px;border-radius:6px;font-size:12px;color:var(--a2);margin:10px 0}
h4{font-size:13px;color:var(--a);margin:16px 0 8px}
.step{display:grid;grid-template-columns:24px 1fr;gap:10px;padding:10px 0;border-bottom:1px solid var(--b)}
.sn{font:12px "IBM Plex Mono",monospace;color:var(--a)}.step code{display:block;background:var(--s2);padding:7px 10px;border-radius:6px;font:12px "IBM Plex Mono",monospace;white-space:pre-wrap;word-break:break-all;color:var(--a2)}
.step p{margin:4px 0 0;color:var(--m);font-size:12px}.cp{float:right;background:transparent;border:1px solid var(--b);color:var(--m);border-radius:5px;cursor:pointer;font-size:10px;padding:2px 7px}
.out{background:#0b0d10;border-left:3px solid var(--a2);padding:8px 12px;border-radius:0 6px 6px 0;font:12px/1.6 "IBM Plex Mono",monospace;color:#a8e6a3;white-space:pre-wrap;margin:6px 0 0}
.tw{overflow-x:auto}.tw table{border-collapse:collapse;width:100%;font-size:12px}.tw th,.tw td{border:1px solid var(--b);padding:7px 10px;text-align:left;vertical-align:top}.tw th{color:var(--a);background:var(--s2)}
.verify{background:color-mix(in srgb,var(--a2) 12%,transparent);border-left:3px solid var(--a2);padding:10px 14px;border-radius:0 6px 6px 0;margin:12px 0;font-size:13px}.verify p{margin:4px 0 0}
.quiz{margin:12px 0;padding:12px;background:var(--s2);border-radius:8px}.qq{margin:0 0 8px;font-size:13px}
.opts{display:flex;flex-direction:column;gap:6px}.opt{display:flex;gap:8px;align-items:flex-start;font-size:13px;cursor:pointer;padding:6px 8px;border-radius:6px}.opt:hover{background:var(--s)}
.opt input{accent-color:var(--a2);margin-top:4px}.opt.correct{background:color-mix(in srgb,var(--ok) 16%,transparent)}.opt.wrong{background:color-mix(in srgb,var(--bad) 16%,transparent)}
.qa{margin-top:8px;font-size:12px;padding:8px 10px;border-radius:6px}.qa.ok{color:var(--ok)}.qa.no{color:var(--bad)}
.done{display:flex;gap:8px;align-items:center;color:var(--m);font-size:12px;cursor:pointer;margin-top:14px}.done input{accent-color:var(--a2);width:16px;height:16px}
.term{background:#080a0d;border:1px solid var(--b);border-radius:9px;padding:14px;font:12px "IBM Plex Mono",monospace;color:#a8e6a3;min-height:150px;max-height:260px;overflow:auto;white-space:pre-wrap}
.term input{display:block;width:100%;background:transparent;border:0;outline:0;color:var(--a);font:inherit;margin-top:8px}
.hint{color:var(--m);font-size:12px}
@media(max-width:700px){.wrap{padding:18px 14px}.hero h2{font-size:22px}}
</style></head><body>
<header><h1>实战课程</h1><small>零基础 → 真会 → 比赛</small><div class="bar"><i id="bar"></i></div><span id="pg" style="font-size:11px;color:var(--m)"></span></header>
<div class="wrap">
<div class="hero"><h2>这里不是文档，是动手清单</h2>
<p>每个实验都按「为什么 → 原理 → 环境 → 分步命令(含预期输出) → 踩坑排查 → 验收 → 自测批改」闭环设计。做完勾选，进度自动保存在本机。</p>
<div class="route">学习顺序：<b>模块 1 Linux 地基</b> → <b>模块 2 Docker</b> → <b>模块 3–5 AWS 主线（人社口/世赛选拔）</b> → <b>模块 6–8 省赛三模块（教育口）</b></div>
</div>
<div class="mods">__MODNAV__</div>
__MODS__
<h2 style="font:700 21px 'Noto Serif SC',serif;border-bottom:1px solid var(--b);padding-bottom:10px">附：本地命令练习器</h2>
<p class="hint">在下面输入命令并回车，用模拟器熟悉命令（仅供热身，真实实验请在 Docker / K8s / 云环境做）。支持 pwd / ls / cd / mkdir / echo / cat / whoami / chmod / ss / ip / ps / docker / help / clear。</p>
<div class="term" id="term">模拟终端 v2.0 — 输入 help 查看命令
root@wsc:~$ <input id="cmd" autocomplete="off" spellcheck="false" placeholder="输入命令..."></div>
</div>
<script>
function go(id){document.getElementById(id).scrollIntoView({behavior:'smooth'});}
function cp(b){const t=b.nextElementSibling.textContent;navigator.clipboard.writeText(t).then(()=>{b.textContent='已复制';setTimeout(()=>b.textContent='复制',1200);});}

// 进度统计
const allLabs=()=>document.querySelectorAll('[data-lab]');
function upd(){
  const labs=allLabs();const done=document.querySelectorAll('.done-cb:checked');
  const p=labs.length?Math.round(done.length/labs.length*100):0;
  document.getElementById('bar').style.width=p+'%';
  document.getElementById('pg').textContent=done.length+'/'+labs.length;
}
function saveState(){
  allLabs().forEach((lab,i)=>{
    const cb=lab.querySelector('.done-cb');
    localStorage.setItem('lab-'+i,cb.checked?'1':'0');
  });
}
document.addEventListener('change',e=>{
  if(e.target.matches('.done-cb')){upd();saveState();}
  if(e.target.matches('.opt input')){grade(e.target);}
});

// 自测批改
function grade(input){
  const quiz=input.closest('.quiz');const ans=parseInt(input.dataset.ans);
  const box=quiz.querySelector('.qa');const opts=quiz.querySelectorAll('.opt');
  opts.forEach(o=>o.classList.remove('correct','wrong'));
  const pick=parseInt(input.value);
  if(pick===ans){
    opts[pick].classList.add('correct');
    box.hidden=false;box.className='qa ok';box.textContent='✓ 正确。'+input.dataset.why;
  }else{
    opts[pick].classList.add('wrong');opts[ans].classList.add('correct');
    box.hidden=false;box.className='qa no';box.textContent='✗ 正确答案：'+quiz.querySelectorAll('.opt')[ans].innerText+'。'+input.dataset.why;
  }
}

// 恢复勾选
window.addEventListener('DOMContentLoaded',()=>{
  allLabs().forEach((lab,i)=>{
    const cb=lab.querySelector('.done-cb');
    if(localStorage.getItem('lab-'+i)==='1')cb.checked=true;
  });
  upd();
});

// 模拟终端 v2
let cwd='~';
const fs={'/':['home','etc','var'],'~':['lab1','lab2','hello.txt'],'~/lab1':['docs'],'~/lab1/docs':[]};
const out=document.getElementById('term'),inp=document.getElementById('cmd');
function print(s){const d=document.createElement('div');d.textContent=s;out.insertBefore(d,inp);out.scrollTop=out.scrollHeight;}
function cur(){return fs[cwd]?cwd:'~';}
inp.addEventListener('keydown',e=>{
  if(e.key!=='Enter')return;e.preventDefault();
  const line=inp.value.trim();inp.value='';
  if(!line)return;
  print('root@wsc:'+cwd+'$ '+line);
  const [c]=line.split(/\s+/);const arg=line.slice(c.length).trim();
  if(c==='help')print('可用: pwd whoami ls cd mkdir echo cat chmod ss ip ps docker docker-ps help clear');
  else if(c==='pwd')print('/home/wsc'+(cwd==='~'?'':'/'+cwd));
  else if(c==='whoami')print('root');
  else if(c==='ls')print((fs[cur()]||['(空)']).join('  '));
  else if(c==='cd'){if(!arg||arg==='~')cwd='~';else if((fs[cur()]||[]).includes(arg))cwd=cur()+'/'+arg;else if(arg==='..')cwd='~';else print('cd: 无此目录: '+arg);}
  else if(c==='mkdir'){if(arg){fs[cur()]=fs[cur()]||[];if(!fs[cur()].includes(arg))fs[cur()].push(arg);print('已创建目录 '+arg);}else print('mkdir: 缺少目录名');}
  else if(c==='echo')print(arg);
  else if(c==='cat')print(arg==='hello.txt'?'Hello WSC':'cat: 无此文件: '+arg);
  else if(c==='chmod')print('（权限已变更，真实环境用 ls -l 查看）');
  else if(c==='ss')print('LISTEN 0.0.0.0:22  0.0.0.0:*  users:((sshd))');
  else if(c==='ip')print('inet 172.17.0.2/16  eth0');
  else if(c==='ps')print('root  1  /sbin/init');
  else if(c==='docker'){
    if(arg==='ps')print('CONTAINER ID  IMAGE   STATUS  PORTS\\nabc123  nginx  Up  0.0.0.0:8080->80/tcp');
    else print('（docker 命令请在真实 Docker Desktop 环境执行）');
  }
  else if(c==='clear'){out.innerHTML='';out.appendChild(inp);}
  else print(c+': command not found（请在真实 Docker / K8s / 云环境执行）');
});
</script></body></html>'''

out = TPL.replace('__MODNAV__', MODNAV).replace('__MODS__', MODS)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(out)
print('生成完成:', OUT, '| 模块:', len(MODULES), '| 大小(字符):', len(out))
