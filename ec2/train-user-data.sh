#!/bin/bash
exec > /var/log/run.log 2>&1
shutdown -h +20                                   # 안전장치 : 20분이 지나면 꺼진다
export HOME=/root PATH=/root/.local/bin:$PATH
MONTH=2024-02

IMDS=http://169.254.169.254/latest
TOKEN=$(curl -s -X PUT $IMDS/api/token -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
meta() { curl -s -H "X-aws-ec2-metadata-token: $TOKEN" $IMDS/meta-data/$1; }
REGION=$(meta placement/region)
IID=$(meta instance-id)

set -x                                            # 여기부터 돌린 명령을 로그에 적는다
export AWS_DEFAULT_REGION=$REGION
ACCT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=mlops-data-$ACCT                           # 내 PC 에서 만든 bucket
OUT=s3://$BUCKET/runs/$IID
finish() { aws s3 cp /var/log/run.log $OUT/run.log; shutdown -h now; }
trap finish EXIT                                  # 끝나면 로그를 올리고 스스로 꺼진다

set -e                                            # 준비가 실패하면 여기서 멈춘다
dnf install -y git time
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/itda-camp/aws-taxi-lab /root/aws-taxi-lab
cd /root/aws-taxi-lab
uv sync --frozen
uv run dvc remote add --local -d s3 s3://$BUCKET/taxi   # 데이터는 내 bucket 에서
uv run dvc pull
set +e                                            # 학습과 게이트는 종료 코드를 받아 적는다

/usr/bin/time -v -o /root/time.txt uv run python train.py $MONTH; TRAIN=$?
grep "Maximum resident" /root/time.txt
uv run python gate.py $MONTH; GATE=$?

echo "{\"month\": \"$MONTH\", \"commit\": \"$(git rev-parse --short HEAD)\", \"arch\": \"$(uname -m)\", \"train_exit\": $TRAIN, \"gate_exit\": $GATE}" > /root/result.json
aws s3 cp /root/result.json $OUT/result.json
[ -f metrics/$MONTH.json ] && aws s3 cp metrics/$MONTH.json $OUT/metrics.json
