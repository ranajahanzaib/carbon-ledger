.PHONY: install setup data-fetch data-inspect data-ingest data-coverage dev dev-api test build lint docker-up docker-down

install:
	uv sync --project services/analytics
	pnpm install

setup:
	$(MAKE) data-ingest

data-fetch:
	uv run --project services/analytics --directory services/analytics python -m app.ingestion.berkeley

data-inspect:
	uv run --project services/analytics --directory services/analytics python -m app.ingestion.berkeley --discover

data-ingest: data-fetch

data-coverage:
	cat data/manifests/berkeley-v2026-10.json

dev:
	@echo "Start analytics with 'make dev-api' and the web app with 'pnpm dev' in separate terminals."

dev-api:
	uv run --project services/analytics --directory services/analytics uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

test:
	uv run --project services/analytics --directory services/analytics pytest -q

build:
	pnpm build

lint:
	pnpm lint

docker-up:
	docker compose up --build

docker-down:
	docker compose down
