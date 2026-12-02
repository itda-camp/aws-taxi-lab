"""2024-01~06 달 파일을 받아 .dvc 파일의 md5 와 같은지 확인하고 DVC 캐시에 넣는다."""

import hashlib
import subprocess
import sys
from pathlib import Path

MONTHS = ["2024-01", "2024-02", "2024-03", "2024-04", "2024-05", "2024-06"]

for month in MONTHS:
    subprocess.run([sys.executable, "fetch.py", month], check=True)
    path = Path(f"data/green/{month}.parquet")
    want = Path(f"{path}.dvc").read_text().split("md5: ")[1].split()[0]
    if hashlib.md5(path.read_bytes()).hexdigest() != want:
        sys.exit(f"{month} 의 md5 가 .dvc 파일과 다르다")

subprocess.run([sys.executable, "-m", "dvc", "commit", "-f", "-q"], check=True)
print("여섯 달 준비 끝")
