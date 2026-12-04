import hashlib
import json
import os
import sys
from pathlib import Path

import joblib
import mlflow
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

from taxi import load

month = sys.argv[1]
prev = [str(p - i) for p in [pd.Period(month, "M")] for i in (3, 2, 1)]
prev = [m for m in prev if Path(f"data/green/{m}.parquet").exists()]
if not prev:
    print(f"{month}: 앞선 달 파일이 없어 건너뛴다")
    sys.exit(99)  # BashOperator 는 99 를 skipped 로 본다

df = pd.concat([load(m) for m in prev + [month]]).sort_values("pickup").reset_index(drop=True)
# zone 의 지난 운행 평균 — 운행이 끝난 시각에 알려진다(point-in-time)
feat = df[["zone", "dropoff", "minutes"]].sort_values("dropoff")
feat["zone_avg"] = feat.groupby("zone")["minutes"].transform(lambda s: s.expanding().mean())
feat = feat.rename(columns={"dropoff": "known_at"})[["zone", "known_at", "zone_avg"]]
df["zone_avg"] = pd.merge_asof(df, feat, left_on="pickup", right_on="known_at", by="zone")["zone_avg"]

X = ["trip_distance", "hour", "zone_avg"]
tr, te = df["pickup"] < pd.Timestamp(month + "-01"), df["pickup"] >= pd.Timestamp(month + "-01")
model = HistGradientBoostingRegressor(random_state=42).fit(df.loc[tr, X], df.loc[tr, "minutes"])
mae = mean_absolute_error(df.loc[te, "minutes"], model.predict(df.loc[te, X]))
baseline = mean_absolute_error(df.loc[te, "minutes"], [df.loc[tr, "minutes"].median()] * te.sum())

mlflow.set_experiment("taxi")
with mlflow.start_run(run_name=month) as run:
    mlflow.log_params({"month": month, "train_months": ",".join(prev), "train_rows": int(tr.sum()), "test_rows": int(te.sum()),
                       "data_md5": hashlib.md5(open(f"data/green/{month}.parquet", "rb").read()).hexdigest()})
    mlflow.log_metrics({"mae": mae, "baseline_mae": baseline})
    mlflow.set_tag("airflow_run_id", os.environ.get("AIRFLOW_CTX_DAG_RUN_ID", "-"))
    # 예측에 쓸 모델과 zone 마다 가장 새 zone_avg 를 파일 하나로 남긴다
    joblib.dump({"model": model, "zone_avg": feat.groupby("zone")["zone_avg"].last().to_dict()}, "model.joblib")
    mlflow.log_artifact("model.joblib")
Path("metrics").mkdir(exist_ok=True)
json.dump({"mae": mae, "baseline_mae": baseline, "run_id": run.info.run_id}, open(f"metrics/{month}.json", "w"))
print(f"{month} train={prev} mae={mae:.2f} baseline={baseline:.2f} run_id={run.info.run_id}")
