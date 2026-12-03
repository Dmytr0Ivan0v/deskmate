DEV = docker compose -f deploy/docker-compose.yml

.PHONY: install infra down migrate migration seed webhooks api site app test check build

install:
	cd api && uv sync
	cd site && npm ci
	cd app && npm ci

# postgres :5450, redis :6395
infra:
	$(DEV) up -d

down:
	$(DEV) down

migrate:
	cd api && uv run --env-file ../deploy/.env alembic upgrade head

# make migration m='add some column'; compares the models with the dev database
migration:
	cd api && uv run --env-file ../deploy/.env alembic revision --autogenerate -m '$(m)'

# the schools of config.yaml with the level test; safe to run again
seed:
	cd api && uv run --env-file ../deploy/.env python -m deskmate.seed

# make webhooks c=set|info|delete; set points both bots at PUBLIC_URL, info shows Telegram's last delivery error
webhooks:
	cd api && uv run --env-file ../deploy/.env python -m deskmate.webhooks $(c)

api:
	cd api && uv run --env-file ../deploy/.env uvicorn deskmate.app:app --reload --port 8051

# the outer page, http://127.0.0.1:4324
site:
	cd site && npm run dev

# the product, http://127.0.0.1:4325/mini/?school=maple and /dashboard/?school=maple
app:
	cd app && npm run dev

# needs make infra: the API tests run on a database of their own, deskmate_test
test:
	cd api && uv run --env-file ../deploy/.env pytest

check:
	cd site && npm run check
	cd app && npm run check

build:
	cd site && npm run build
	cd app && npm run build
