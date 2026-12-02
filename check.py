import sys

import pandas as pd

COLUMNS = ["VendorID", "lpep_pickup_datetime", "lpep_dropoff_datetime", "store_and_fwd_flag", "RatecodeID",
           "PULocationID", "DOLocationID", "passenger_count", "trip_distance", "fare_amount", "extra", "mta_tax",
           "tip_amount", "tolls_amount", "ehail_fee", "improvement_surcharge", "total_amount", "payment_type",
           "trip_type", "congestion_surcharge"]

month, strict = sys.argv[1], "--strict" in sys.argv
raw = pd.read_parquet(f"data/green/{month}.parquet")
start = pd.Timestamp(month + "-01")
end = start + pd.offsets.MonthBegin(1)
pickup = raw["lpep_pickup_datetime"]
minutes = (raw["lpep_dropoff_datetime"] - pickup).dt.total_seconds() / 60
new, missing = sorted(set(raw.columns) - set(COLUMNS)), sorted(set(COLUMNS) - set(raw.columns))

print(f"{month} 행 {len(raw):,}")
print(f"기간 밖 승차 {(~pickup.between(start, end, inclusive='left')).mean():.2%}")
print(f"소요 1~120분 밖 {(~minutes.between(1, 120)).mean():.2%}")
errors = []
if len(raw) < 10_000:
    errors.append("행이 1만 개보다 적다")
if missing:
    errors.append(f"빠진 열 {missing}")
if new:
    if strict:
        errors.append(f"새 열 {new}")
    else:
        print(f"WARN 새 열 {new}")
for e in errors:
    print("FAIL", e)
sys.exit(1 if errors else 0)
