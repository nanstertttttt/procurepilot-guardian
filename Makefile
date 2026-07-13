.PHONY: up down lint format test migrate

up:
	docker compose up --build
down:
	docker compose down
lint:
	docker compose run --rm backend ruff check .
	docker compose run --rm frontend npm run lint
format:
	docker compose run --rm backend ruff format .
	docker compose run --rm frontend npm run format
test:
	docker compose run --rm backend pytest
migrate:
	docker compose run --rm backend alembic upgrade head
