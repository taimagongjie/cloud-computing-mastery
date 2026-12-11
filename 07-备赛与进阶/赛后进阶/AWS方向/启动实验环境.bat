@echo off
chcp 65001 >nul
title AWS 练习环境启动器
echo ================================================
echo   AWS 备赛练习环境 - 一键启动
echo ================================================
echo.

where docker >nul 2>&1
if errorlevel 1 (
  echo [错误] 未找到 docker 命令，请先安装 Docker Desktop
  pause
  exit /b 1
)

echo [1/4] 检查 Docker 引擎...
docker info >nul 2>&1
if errorlevel 1 (
  echo       Docker 未运行，正在启动 Docker Desktop...
  start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
  set "WAITN=0"
  :waitdocker
  timeout /t 5 /nobreak >nul
  docker info >nul 2>&1
  if not errorlevel 1 goto dockerok
  set /a WAITN+=1
  if %WAITN% lss 36 goto waitdocker
  echo [错误] Docker 启动超时（3 分钟）。请手动打开 Docker Desktop，等它显示 Running 后再运行本脚本。
  pause
  exit /b 1
)
:dockerok
echo       Docker 引擎就绪

echo [2/4] 准备 LocalStack 容器...
docker ps -a --format "{{.Names}}" | findstr /x "localstack" >nul 2>&1
if errorlevel 1 (
  echo       首次运行，创建 LocalStack 3.8 容器...
  docker run -d --name localstack -p 4566:4566 -e SERVICES=s3,iam,lambda,cloudformation,sns,sqs,dynamodb,sts localstack/localstack:3.8 >nul
) else (
  docker start localstack >nul 2>&1
)
echo       LocalStack 容器已启动

echo [3/4] 等待服务就绪（最多 60 秒）...
set /a WAITN=0
:waitls
timeout /t 3 /nobreak >nul
curl -s -o nul -w "%%{http_code}" http://localhost:4566/_localstack/health 2>nul | findstr "200" >nul
if not errorlevel 1 goto ready
set /a WAITN+=1
if %WAITN% lss 20 goto waitls
echo       [警告] 健康检查未通过，请执行: docker logs localstack
goto tips

:ready
echo       LocalStack 健康检查通过

:tips
echo.
echo ================================================
echo   环境就绪！下一步：
echo   1. 双击「进入Linux环境.bat」选 1 进入 Ubuntu
echo   2. 在 Linux 里测试：
echo      aws --endpoint-url=http://host.docker.internal:4566 s3 ls
echo   3. 浏览器打开 docs\视频课程中心.html 开始学习
echo ================================================
echo.
echo   测试命令（Windows 本机直接跑）：
echo   docker exec linux-lab aws --endpoint-url=http://host.docker.internal:4566 s3 ls
echo.
pause