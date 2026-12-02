import pandas as pd


def load(month: str, max_minutes: int = 120) -> pd.DataFrame:
    """month 달의 그린 택시 운행을 읽어, 소요 시간이 1~max_minutes 분인 운행만 돌려준다."""
    df = pd.read_parquet(f"data/green/{month}.parquet")
    df = df.rename(columns={"lpep_pickup_datetime": "pickup", "lpep_dropoff_datetime": "dropoff", "PULocationID": "zone"})
    df["minutes"] = (df["dropoff"] - df["pickup"]).dt.total_seconds() / 60
    start = pd.Timestamp(month + "-01")
    end = start + pd.offsets.MonthBegin(1)
    df = df[(df["pickup"] >= start) & (df["pickup"] < end) & df["minutes"].between(1, max_minutes)]
    df["hour"] = df["pickup"].dt.hour
    return df
