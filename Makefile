DEV = docker compose -f deploy/docker-compose.yml
PROD = docker compose -f deploy/docker-compose.prod.yml

.PHONY: install infra down migrate migration seed decks webhooks tunnel api site app test check build e2e prod prod-webhooks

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

# the ready decks: backs by a model, terms read to mp3; once, with OPENAI_API_KEY in deploy/.env
decks:
	cd api && uv run --env-file ../deploy/.env python scripts/make_decks.py

# make webhooks c=set|info|delete; set points both bots at PUBLIC_URL, info shows Telegram's last delivery error
webhooks:
	cd api && uv run --env-file ../deploy/.env python -m deskmate.webhooks $(c)

# PUBLIC_URL -> make app, so Telegram reaches the local webhooks and Mini App;
# the Host header is rewritten to localhost, which Vite accepts
tunnel:
	docker run --rm -it --net=host --env-file deploy/.env ngrok/ngrok:latest \
		http 4325 --url $(shell sed -n 's/^PUBLIC_URL=//p' deploy/.env) --host-header=rewrite

# an open event log would hold a reload forever: after 2 s uvicorn closes it, the browser reconnects
api:
	cd api && uv run --env-file ../deploy/.env uvicorn deskmate.app:app --reload --port 8051 --timeout-graceful-shutdown 2

# the outer page, http://127.0.0.1:4324
site:
	cd site && npm run dev

# the product, http://127.0.0.1:4325/mini/?school=maple and /dashboard/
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

# the production build in a browser: make prod first (WEB_PORT=8052 on a machine where 8050 is taken)
e2e:
	cd site && E2E_URL=http://127.0.0.1:$${WEB_PORT:-8050} npx playwright test

# on the server: the whole stack, migrations and the two schools included
prod:
	$(PROD) up -d --build

# make prod-webhooks c=set|info|delete; see deploy/cloudflare.md.
# A container of its own: a second aiogram process inside the running api would cross its memory limit.
prod-webhooks:
	$(PROD) run --rm --no-deps -T api /opt/venv/bin/python -m deskmate.webhooks $(c)
