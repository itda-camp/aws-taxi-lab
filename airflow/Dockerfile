FROM apache/airflow:3.4.0
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/airflow/taxi-venv \
    UV_LINK_MODE=copy
CMD ["standalone"]
