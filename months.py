import mlflow

runs = mlflow.search_runs(
    experiment_names=["taxi"], filter_string="tags.airflow_run_id != '-'", order_by=["params.month"]
)
cols = ["params.month", "params.train_months", "metrics.mae", "metrics.baseline_mae", "tags.gate", "tags.airflow_run_id"]
print(runs[cols].round(2).to_string(index=False))
