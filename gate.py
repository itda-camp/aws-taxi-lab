import json
import sys

import mlflow

month = sys.argv[1]
m = json.load(open(f"metrics/{month}.json"))
passed = m["mae"] < m["baseline_mae"]
mlflow.MlflowClient().set_tag(m["run_id"], "gate", "pass" if passed else "fail")
print(f"{'PASS' if passed else 'FAIL'} {month} mae={m['mae']:.2f} baseline={m['baseline_mae']:.2f}")
sys.exit(0 if passed else 1)
