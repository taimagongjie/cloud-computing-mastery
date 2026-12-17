#!/bin/bash
# 架构分自查探针（只读）：把「65_架构分40分自查表」里能用 API 查的项跑一遍
# 用法：AWS_REGION=us-east-1 bash score-check.sh
# 注意：这是训练用探针，不是官方评分；官方评分表赛前密封。
set -uo pipefail

REGION="${AWS_REGION:-us-east-1}"
TOTAL=0
SCORE=0

chk() { # id desc points ok
  local id="$1" desc="$2" pts="$3" ok="$4"
  TOTAL=$((TOTAL + pts))
  if [ "$ok" = "1" ]; then
    SCORE=$((SCORE + pts))
    printf "  [%s] %-34s PASS (%s/%s)\n" "$id" "$desc" "$pts" "$pts"
  else
    printf "  [%s] %-34s FAIL (0/%s)\n" "$id" "$desc" "$pts"
  fi
}

has() { [ -n "${1// /}" ] && [ "${1// /}" != "None" ]; }

q() { aws "$@" --region "$REGION" --output text 2>/dev/null || true; }

echo "== 架构分自查（区域：$REGION）=="

VPC=$(q ec2 describe-vpcs --filters Name=tag:Project,Values=GameDay --query 'Vpcs[0].VpcId')
[ -z "$VPC" ] && VPC=$(q ec2 describe-vpcs --filters Name=is-default,Values=false --query 'Vpcs[0].VpcId')
echo "VPC=$VPC"
if [ -z "$VPC" ]; then echo "找不到 VPC，先跑 vpc-create.sh"; exit 1; fi

# ---------------- A 网络 9 ----------------
AZS=$(q ec2 describe-subnets --filters Name=vpc-id,Values="$VPC" --query 'Subnets[].AvailabilityZone' | tr '\t' '\n' | sort -u | grep -c .)
chk A1 "VPC 子网跨 ≥2 AZ" 2 "$([ "$AZS" -ge 2 ] && echo 1 || echo 0)"

PUB=$(q ec2 describe-subnets --filters Name=vpc-id,Values="$VPC" Name=map-public-ip-on-launch,Values=true --query 'Subnets[].SubnetId')
PRI=$(q ec2 describe-subnets --filters Name=vpc-id,Values="$VPC" Name=map-public-ip-on-launch,Values=false --query 'Subnets[].SubnetId')
chk A2 "公有/私有子网分离" 2 "$(has "$PUB" && has "$PRI" && echo 1 || echo 0)"

IGW_RT=$(q ec2 describe-route-tables --filters Name=vpc-id,Values="$VPC" \
  --query "RouteTables[].Routes[?DestinationCidrBlock=='0.0.0.0/0' && GatewayId!='null'].GatewayId" | grep -c igw)
NAT_RT=$(q ec2 describe-route-tables --filters Name=vpc-id,Values="$VPC" \
  --query "RouteTables[].Routes[?DestinationCidrBlock=='0.0.0.0/0' && NatGatewayId!='null'].NatGatewayId" | grep -c nat)
chk A3 "IGW + NAT 路由存在" 2 "$([ "$IGW_RT" -ge 1 ] && [ "$NAT_RT" -ge 1 ] && echo 1 || echo 0)"

DBOPEN=$(q ec2 describe-security-groups --filters Name=vpc-id,Values="$VPC" \
  --query "SecurityGroups[].IpPermissions[?FromPort==\`3306\`].IpRanges[].CidrIp" | tr '\t' '\n' | grep -c '0.0.0.0/0')
chk A4 "3306 未对 0.0.0.0/0 开放" 2 "$([ "$DBOPEN" -eq 0 ] && echo 1 || echo 0)"

VPCNAME=$(q ec2 describe-vpcs --vpc-ids "$VPC" --query 'Vpcs[0].Tags[?Key==`Name`].Value')
chk A5 "VPC 有 Name 标签" 1 "$(has "$VPCNAME" && echo 1 || echo 0)"

# ---------------- B 计算 3（机检部分） ----------------
INST=$(q ec2 describe-instances --filters Name=instance-state-name,Values=running \
  --query 'Reservations[].Instances[].[InstanceId,Placement.AvailabilityZone,IamInstanceProfile.Arn,Tags[?Key==`Project`].Value|[0]]')
INSTN=$(echo "$INST" | grep -c . || true)
NOTAG=$(echo "$INST" | awk -F'\t' 'NF>=4 && ($4=="" || $4=="None")' | grep -c . || true)
chk B1 "运行中实例全部有 Project 标签" 1 "$([ "$INSTN" -gt 0 ] && [ "$NOTAG" -eq 0 ] && echo 1 || echo 0)"

LT=$(q ec2 describe-launch-templates --query 'LaunchTemplates[].LaunchTemplateId')
chk B2 "存在启动模板" 1 "$(has "$LT" && echo 1 || echo 0)"

INSTAZ=$(echo "$INST" | awk -F'\t' 'NF>=2{print $2}' | sort -u | grep -c . || true)
chk B5 "实例分布在 ≥2 AZ" 1 "$([ "$INSTAZ" -ge 2 ] && echo 1 || echo 0)"

# ---------------- C 弹性 9 ----------------
ALB=$(q elbv2 describe-load-balancers --query 'LoadBalancers[].LoadBalancerArn')
chk C1 "存在 ALB" 2 "$(has "$ALB" && echo 1 || echo 0)"

HEALTHY=0
for tg in $(q elbv2 describe-target-groups --query 'TargetGroups[].TargetGroupArn' | tr '\t' '\n'); do
  [ -z "$tg" ] && continue
  n=$(q elbv2 describe-target-health --target-group-arn "$tg" --query 'TargetHealthDescriptions[?TargetHealth.State==`healthy`].Target.Id' | grep -c . || true)
  HEALTHY=$((HEALTHY + n))
done
chk C2 "目标组有 healthy 目标" 1 "$([ "$HEALTHY" -ge 1 ] && echo 1 || echo 0)"

ASG=$(q autoscaling describe-auto-scaling-groups --query 'AutoScalingGroups[0].[AutoScalingGroupName,VPCZoneIdentifier,MinSize]')
ASGZONE=$(echo "$ASG" | awk -F'\t' '{print $2}')
ASGMIN=$(echo "$ASG" | awk -F'\t' '{print $3}')
ASGAZ=0
if has "$ASGZONE"; then
  ASGAZ=$(q ec2 describe-subnets --subnet-ids $(echo "$ASGZONE" | tr ',' ' ') --query 'Subnets[].AvailabilityZone' | tr '\t' '\n' | sort -u | grep -c . || true)
fi
chk C3 "ASG 跨 ≥2 AZ" 2 "$([ "${ASGAZ:-0}" -ge 2 ] && echo 1 || echo 0)"

POL=$(q autoscaling describe-policies --query 'ScalingPolicies[].PolicyName')
chk C4 "存在扩缩策略" 2 "$(has "$POL" && echo 1 || echo 0)"
chk C5 "ASG 最小容量 ≥2" 1 "$([ "${ASGMIN:-0}" -ge 2 ] && echo 1 || echo 0)"

ALBAZ=0
if has "$ALB"; then
  ALBAZ=$(q elbv2 describe-load-balancers --load-balancer-arns $(echo "$ALB" | tr '\t' ' ') \
    --query 'LoadBalancers[].AvailabilityZones[].ZoneName' | tr '\t' '\n' | sort -u | grep -c . || true)
fi
chk C6 "ALB 跨 ≥2 AZ" 1 "$([ "${ALBAZ:-0}" -ge 2 ] && echo 1 || echo 0)"

# ---------------- D 数据 6（机检部分） ----------------
RDS=$(q rds describe-db-instances --query 'DBInstances[0].[DBInstanceIdentifier,MultiAZ,StorageEncrypted,BackupRetentionPeriod]')
chk D1 "存在 RDS 实例" 2 "$(has "$(echo "$RDS" | awk -F'\t' '{print $1}')" && echo 1 || echo 0)"
chk D2 "RDS 多 AZ" 1 "$([ "$(echo "$RDS" | awk -F'\t' '{print $2}')" = "True" ] && echo 1 || echo 0)"

EFS=$(q efs describe-file-systems --query 'FileSystems[0].[FileSystemId,Encrypted]')
chk D4 "存在 EFS" 1 "$(has "$(echo "$EFS" | awk -F'\t' '{print $1}')" && echo 1 || echo 0)"

RDSENC=$(echo "$RDS" | awk -F'\t' '{print $3}')
EFSENC=$(echo "$EFS" | awk -F'\t' '{print $2}')
chk D5 "RDS 或 EFS 已加密" 1 "$([ "$RDSENC" = "True" ] || [ "$EFSENC" = "True" ] && echo 1 || echo 0)"

BACKUP=$(echo "$RDS" | awk -F'\t' '{print $4}')
chk D6 "RDS 自动备份 >0 天" 1 "$([ "${BACKUP:-0}" -gt 0 ] && echo 1 || echo 0)"

# ---------------- E 安全 3（机检部分） ----------------
NOIAM=$(echo "$INST" | awk -F'\t' 'NF>=3 && ($3=="" || $3=="None")' | grep -c . || true)
chk E1 "实例挂 IAM 角色" 1 "$([ "$INSTN" -gt 0 ] && [ "$NOIAM" -eq 0 ] && echo 1 || echo 0)"

SSHOPEN=$(q ec2 describe-security-groups --filters Name=vpc-id,Values="$VPC" \
  --query "SecurityGroups[].IpPermissions[?FromPort==\`22\`].IpRanges[].CidrIp" | tr '\t' '\n' | grep -c '0.0.0.0/0')
chk E3 "22 未对 0.0.0.0/0 开放" 1 "$([ "$SSHOPEN" -eq 0 ] && echo 1 || echo 0)"

TRAIL=$(q cloudtrail describe-trails --query 'trailList[].Name')
chk E4 "存在 CloudTrail" 1 "$(has "$TRAIL" && echo 1 || echo 0)"

# ---------------- F 可观测 1 ----------------
ALARM=$(q cloudwatch describe-alarms --query 'MetricAlarms[].AlarmName')
chk F1 "存在 CloudWatch 告警" 1 "$(has "$ALARM" && echo 1 || echo 0)"

echo
echo "== 机检得分：$SCORE / $TOTAL =="
echo
echo "以下项目无法机检，请对照 65 文自查："
echo "  [B3] Server 二进制 + 配置文件正确   (2)"
echo "  [B4] systemd 开机自启               (1)"
echo "  [B6] 实例规格合理                   (1)"
echo "  [D3] test.RdsKillsTest 已初始化     (1)"
echo "  [E2] IAM 最小权限                   (1)"
echo "  [F2] 日志集中到 EFS/CloudWatch      (1)"
echo "  [G1] 架构图/说明                    (1)"
echo "  [G2] 资源命名规范统一               (1)"
echo
echo "目标：赛前 ≥34 分（机检 + 人工），比赛当天冲 38+。"
