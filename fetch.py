import sys
import urllib.request
from pathlib import Path

month = sys.argv[1]  # 2024-01
url = f"https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_{month}.parquet"
out = Path(f"data/green/{month}.parquet")
out.parent.mkdir(parents=True, exist_ok=True)
urllib.request.urlretrieve(url, out)
print(f"{month} {out.stat().st_size:,} bytes")
