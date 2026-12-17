#!/bin/bash
# 第三届省赛训练用：一键建 VPC / 4 子网 / IGW / NAT / 4 安全组
# 需要：aws cli v2 已配置（aws sts get-caller-identity 能通）
# 用法：AWS_REGION=us-east-1 NAME=prod bash vpc-create.sh
set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
NAME="${NAME:-prod}"
CIDR="${CIDR:-10.0.0.0/16}"
MYIP="${MYIP:-0.0.0.0/0}"

say() { echo -e "\n\033[1;36m== $* ==\033[0m"; }
id()  { echo "$1" | tr -d '\r'; }

say "区域与 AZ"
AZ1=$(aws ec2 describe-availability-zones --region "$REGION" \
  --query 'AvailabilityZones[?State==`available`].ZoneName' --output text | awk '{print $1}')
AZ2=$(aws ec2 describe-availability-zones --region "$REGION" \
  --query 'AvailabilityZones[?State==`available`].ZoneName' --output text | awk '{print $2}')
echo "AZ1=$AZ1  AZ2=$AZ2"
[ -n "$AZ1" ] && [ -n "$AZ2" ] || { echo "至少需要 2 个 AZ"; exit 1; }

say "创建 VPC"
VPC=$(id "$(aws ec2 create-vpc --cidr-block "$CIDR" --region "$REGION" --query 'Vpc.VpcId' --output text)")
aws ec2 modify-vpc-attribute --vpc-id "$VPC" --enable-dns-hostnames --region "$REGION"
aws ec2 create-tags --resources "$VPC" --tags Key=Name,Value="$NAME-vpc" Key=Project,Value=GameDay --region "$REGION"
echo "VPC=$VPC"

say "创建 4 个子网"
mk_subnet() {
  local cidr="$1" az="$2" name="$3" public="$4"
  local s
  s=$(id "$(aws ec2 create-subnet --vpc-id "$VPC" --cidr-block "$cidr" \
        --availability-zone "$az" --region "$REGION" --query 'Subnet.SubnetId' --output text)")
  aws ec2 create-tags --resources "$s" --tags Key=Name,Value="$name" Key=Project,Value=GameDay --region "$REGION"
  if [ "$public" = "yes" ]; then
    aws ec2 modify-subnet-attribute --subnet-id "$s" --map-public-ip-on-launch --region "$REGION"
  fi
  echo "$s"
}
PUB1=$(mk_subnet 10.0.1.0/24  "$AZ1" "$NAME-public-1a" yes)
PUB2=$(mk_subnet 10.0.2.0/24  "$AZ2" "$NAME-public-1b" yes)
PRI1=$(mk_subnet 10.0.11.0/24 "$AZ1" "$NAME-private-1a" no)
PRI2=$(mk_subnet 10.0.12.0/24 "$AZ2" "$NAME-private-1b" no)
echo "PUB1=$PUB1 PUB2=$PUB2 PRI1=$PRI1 PRI2=$PRI2"

say "互联网网关"
IGW=$(id "$(aws ec2 create-internet-gateway --region "$REGION" --query 'InternetGateway.InternetGatewayId' --output text)")
aws ec2 attach-internet-gateway --internet-gateway-id "$IGW" --vpc-id "$VPC" --region "$REGION"
aws ec2 create-tags --resources "$IGW" --tags Key=Name,Value="$NAME-igw" --region "$REGION"

say "NAT 网关（放在公有子网 1a）"
EIP=$(id "$(aws ec2 allocate-address --domain vpc --region "$REGION" --query 'AllocationId' --output text)")
NAT=$(id "$(aws ec2 create-nat-gateway --subnet-id "$PUB1" --allocation-id "$EIP" \
      --region "$REGION" --query 'NatGateway.NatGatewayId' --output text)")
aws ec2 create-tags --resources "$NAT" --tags Key=Name,Value="$NAME-nat-1a" --region "$REGION"
echo "NAT=$NAT（创建需要 1–2 分钟）"

say "路由表"
RT_PUB=$(id "$(aws ec2 create-route-table --vpc-id "$VPC" --region "$REGION" --query 'RouteTable.RouteTableId' --output text)")
aws ec2 create-route --route-table-id "$RT_PUB" --destination-cidr-block 0.0.0.0/0 --gateway-id "$IGW" --region "$REGION" >/dev/null
aws ec2 associate-route-table --route-table-id "$RT_PUB" --subnet-id "$PUB1" --region "$REGION" >/dev/null
aws ec2 associate-route-table --route-table-id "$RT_PUB" --subnet-id "$PUB2" --region "$REGION" >/dev/null
aws ec2 create-tags --resources "$RT_PUB" --tags Key=Name,Value="$NAME-rt-public" --region "$REGION"

RT_PRI=$(id "$(aws ec2 create-route-table --vpc-id "$VPC" --region "$REGION" --query 'RouteTable.RouteTableId' --output text)")
aws ec2 create-route --route-table-id "$RT_PRI" --destination-cidr-block 0.0.0.0/0 --nat-gateway-id "$NAT" --region "$REGION" >/dev/null
aws ec2 associate-route-table --route-table-id "$RT_PRI" --subnet-id "$PRI1" --region "$REGION" >/dev/null
aws ec2 associate-route-table --route-table-id "$RT_PRI" --subnet-id "$PRI2" --region "$REGION" >/dev/null
aws ec2 create-tags --resources "$RT_PRI" --tags Key=Name,Value="$NAME-rt-private" --region "$REGION"

say "安全组（三层引用）"
mk_sg() {
  local name="$1" desc="$2"
  id "$(aws ec2 create-security-group --group-name "$name" --description "$desc" \
      --vpc-id "$VPC" --region "$REGION" --query 'GroupId' --output text)"
}
SG_ALB=$(mk_sg "$NAME-sg-alb" "ALB: 80/443 from internet")
SG_WEB=$(mk_sg "$NAME-sg-web" "Web: 8080 from ALB, 22 from admin")
SG_DB=$(mk_sg  "$NAME-sg-db"  "MySQL: 3306 from web")
SG_EFS=$(mk_sg "$NAME-sg-efs" "EFS: 2049 from web")

aws ec2 authorize-security-group-ingress --group-id "$SG_ALB" --region "$REGION" \
  --ip-permissions IpProtocol=tcp,FromPort=80,ToPort=80,IpRanges='[{CidrIp=0.0.0.0/0}]' \
                   IpProtocol=tcp,FromPort=443,ToPort=443,IpRanges='[{CidrIp=0.0.0.0/0}]' >/dev/null
aws ec2 authorize-security-group-ingress --group-id "$SG_WEB" --region "$REGION" \
  --ip-permissions IpProtocol=tcp,FromPort=8080,ToPort=8080,UserIdGroupPairs='[{GroupId='"$SG_ALB"'}]' \
                   IpProtocol=tcp,FromPort=22,ToPort=22,IpRanges='[{CidrIp='"$MYIP"'}]' >/dev/null
aws ec2 authorize-security-group-ingress --group-id "$SG_DB" --region "$REGION" \
  --ip-permissions IpProtocol=tcp,FromPort=3306,ToPort=3306,UserIdGroupPairs='[{GroupId='"$SG_WEB"'}]' >/dev/null
aws ec2 authorize-security-group-ingress --group-id "$SG_EFS" --region "$REGION" \
  --ip-permissions IpProtocol=tcp,FromPort=2049,ToPort=2049,UserIdGroupPairs='[{GroupId='"$SG_WEB"'}]' >/dev/null

say "完成"
cat <<EOF
VPC=$VPC
PUB1=$PUB1 ($AZ1)
PUB2=$PUB2 ($AZ2)
PRI1=$PRI1 ($AZ1)
PRI2=$PRI2 ($AZ2)
IGW=$IGW
NAT=$NAT
RT_PUB=$RT_PUB
RT_PRI=$RT_PRI
SG_ALB=$SG_ALB
SG_WEB=$SG_WEB
SG_DB=$SG_DB
SG_EFS=$SG_EFS

下一步：
1) 建 RDS（子网组选 PRI1+PRI2，SG=$SG_DB），执行 init.sql
2) 起 EC2（PRI1，SG=$SG_WEB），上传 server.py/config.yaml
3) 建 ALB（PUB1+PUB2，SG=$SG_ALB）→ 目标组 8080
4) 建 ASG（PRI1+PRI2，min2/max6）
5) 建 EFS（挂载目标 PRI1+PRI2，SG=$SG_EFS）
EOF
