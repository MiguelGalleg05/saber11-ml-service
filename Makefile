.PHONY: sync pipeline api test lint format docker-build docker-up docker-down smoke clean

sync:
	uv sync

pipeline:
	uv run dvc repro

api:
	uv run uvicorn saber11_ml_service.api.main:app --reload --port 8000

test:
	uv run pytest

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

docker-build:
	docker compose build

docker-up:
	docker compose up --build

docker-down:
	docker compose down

smoke:
	curl -fsS http://localhost:8000/health
	curl -fsS -X POST http://localhost:8000/predict \
		-H "Content-Type: application/json" \
		-d @tests/payload.json

clean:
	rm -rf .pytest_cache .ruff_cache
