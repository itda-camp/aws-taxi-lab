#!/bin/bash
exec > /var/log/setup.log 2>&1
export HOME=/root

IMDS=http://169.254.169.254/latest
TOKEN=$(curl -s -X PUT $IMDS/api/token -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
REGION=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" $IMDS/meta-data/placement/region)

set -ex                                           # 돌린 명령을 로그에 적고, 실패하면 멈춘다
export AWS_DEFAULT_REGION=$REGION
ACCT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=mlops-data-$ACCT                           # 내 PC 에서 만든 bucket

dnf install -y docker git
systemctl enable --now docker
# Amazon Linux 2023 의 docker 패키지에는 Compose 와 buildx 가 없다
PLUGINS=/usr/local/lib/docker/cli-plugins
mkdir -p $PLUGINS
curl -fsSL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64" -o $PLUGINS/docker-compose
curl -fsSL "https://github.com/docker/buildx/releases/download/v0.39.1/buildx-v0.39.1.linux-amd64" -o $PLUGINS/docker-buildx
chmod +x $PLUGINS/*

git clone https://github.com/itda-camp/aws-taxi-lab /srv/aws-taxi-lab
# DVC 의 기본 remote 를 내 bucket 으로 — 이 서버에만 적는다
printf "[core]\n    remote = s3\n['remote \"s3\"']\n    url = s3://$BUCKET/taxi\n" > /srv/aws-taxi-lab/.dvc/config.local
chown -R 50000:0 /srv/aws-taxi-lab                # 컨테이너의 airflow 사용자

cd /srv/aws-taxi-lab/airflow && docker compose up -d --build
date > /var/log/setup.done
