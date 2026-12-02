# aws-taxi-lab

NYC 그린 택시의 소요 시간을 달마다 다시 학습하는 프로젝트에 EC2 용 파일을 더한 실습 저장소다.
「AI Campus MLOps」 과정의 「ML 파이프라인 설계 및 구축 — 도구」 교안에서 쓴다.

| 폴더 | 든 것 |
| --- | --- |
| 맨 위 | 학습 코드(`taxi.py`, `fetch.py`, `check.py`, `train.py`, `gate.py`, `months.py`), `prepare.py`, `uv.lock` |
| `data/green/` | 2024-01~06 달 파일의 `.dvc` 파일 |
| `ec2/` | 역할의 정책 셋, 사용자 데이터 스크립트 둘 |
| `airflow/` | `Dockerfile`, `compose.yml`, `dags/taxi_monthly.py` |

```console
uv sync
uv run python prepare.py
uv run python train.py 2024-02
```
