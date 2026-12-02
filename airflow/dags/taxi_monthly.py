import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag
from airflow.timetables.interval import CronDataIntervalTimetable

M = "{{ data_interval_start.strftime('%Y-%m') }}"
CD = "cd /opt/taxi && "
DVC = "uv run dvc"


@dag(
    schedule=CronDataIntervalTimetable("@monthly", timezone="UTC"),
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
)
def taxi_monthly():
    """달마다 그 달 데이터를 받아 DVC 로 남기고, 검사, 학습, 게이트를 차례로 돈다."""
    fetch = BashOperator(
        task_id="fetch",
        bash_command=CD + f"uv run python fetch.py {M} && {DVC} add data/green/{M}.parquet"
        f" && git add data/green/{M}.parquet.dvc data/green/.gitignore"
        f" && (git diff --cached --quiet || git commit -qm 'data {M}') && {DVC} push",
        retries=2,
    )
    check = BashOperator(task_id="check", bash_command=CD + f"uv run python check.py {M}")
    train = BashOperator(task_id="train", bash_command=CD + f"uv run python train.py {M}", skip_on_exit_code=99)
    gate = BashOperator(task_id="gate", bash_command=CD + f"uv run python gate.py {M}")
    fetch >> check >> train >> gate


taxi_monthly()
