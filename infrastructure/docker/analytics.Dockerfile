FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app
COPY services/analytics/pyproject.toml services/analytics/uv.lock ./
COPY services/analytics/README.md ./README.md
COPY services/analytics/app ./app
COPY data/processed ./data/processed
COPY data/manifests ./data/manifests
RUN uv sync --locked --no-dev
ENV CARBONLEDGER_PROJECTS_PARQUET=/app/data/processed/projects.parquet
EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
