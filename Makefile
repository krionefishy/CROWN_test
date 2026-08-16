.PHONY: install train run test lint format docker

install:
	uv sync

train:
	uv run python -m training.train

run: train
	uv run uvicorn app.main:app --reload

test:
	uv run pytest --cov=app --cov=training --cov-report=term-missing

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy app training

format:
	uv run ruff check --fix .
	uv run ruff format .

docker:
	docker compose up --build

