#!/bin/bash
# EC2 启动模板 user-data（训练用）
# 使用前替换：EFS_ID / RDS_HOST / RDS_PASS
set -euxo pipefail

EFS_ID="${EFS_ID:-fs-xxxxxxxx}"
RDS_HOST="${RDS_HOST:-prod-rds.xxxxxx.us-east-1.rds.amazonaws.com}"
RDS_PASS="${RDS_PASS:-ChangeMe123!}"
APP_DIR=/opt/app
LOG_DIR=/mnt/efs/logs

# 1) 依赖
dnf update -y
dnf install -y python3 python3-pip nfs-utils mariadb105

# 2) 挂 EFS
REGION=$(curl -s http://169.254.169.254/latest/meta-data/placement/region)
mkdir -p /mnt/efs
if ! grep -q "$EFS_ID" /etc/fstab; then
  echo "$EFS_ID.efs.$REGION.amazonaws.com:/ /mnt/efs nfs4 defaults,_netdev,nfsvers=4.1 0 0" >> /etc/fstab
fi
mount -a || true
mkdir -p "$LOG_DIR"
chmod 777 "$LOG_DIR"

# 3) 应用目录
mkdir -p "$APP_DIR"
cd "$APP_DIR"
# server.py / requirements.txt / config.yaml 由 WinSCP 或 CI 上传；
# 若用 S3 分发，可在此处 aws s3 cp。

# 4) 配置（用环境变量渲染，避免手改）
cat > "$APP_DIR/config.yaml" <<EOF
server:
  port: 8080
  max_concurrent: 5
  queue_limit: 20
  queue_wait_seconds: 2
  work_ms: 50
  log_dir: $LOG_DIR
db:
  host: $RDS_HOST
  port: 3306
  user: admin
  password: $RDS_PASS
  database: test
EOF

pip3 install -r "$APP_DIR/requirements.txt" || true

# 5) systemd
cat > /etc/systemd/system/cloudserver.service <<'EOF'
[Unit]
Description=GameDay Server
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/opt/app
ExecStart=/usr/bin/python3 /opt/app/server.py --config /opt/app/config.yaml
Restart=always
RestartSec=3
StandardOutput=append:/mnt/efs/logs/server.log
StandardError=append:/mnt/efs/logs/server.err

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now cloudserver || true
