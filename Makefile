DEV = docker compose -f deploy/docker-compose.yml

.PHONY: install infra down api site app test check build

install:
	cd api && uv sync
	cd site && npm ci
	cd app && npm ci

# postgres :5450, redis :6395
infra:
	$(DEV) up -d

down:
	$(DEV) down

api:
	cd api && uv run --env-file ../deploy/.env uvicorn deskmate.app:app --reload --port 8051

# the outer page, http://127.0.0.1:4324
site:
	cd site && npm run dev

# the product, http://127.0.0.1:4325/mini/?school=maple and /dashboard/?school=maple
app:
	cd app && npm run dev

test:
	cd api && uv run pytest

check:
	cd site && npm run check
	cd app && npm run check

build:
	cd site && npm run build
	cd app && npm run build
