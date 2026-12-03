# Deskmate

A demo of the Telegram bot platform I built for language schools. The code of the original is closed; this one is open.

Two made-up schools, Maple English School and Harbor Language Studio, each with its own bot, on one server.
A student takes a level test in the bot's Mini App and gets a PDF; a teacher opens a dashboard with the school's students,
groups and results.

Live: https://deskmate.devspace.pp.ua (in progress)

## Layout

```
api/     FastAPI: JSON API for the Mini App and the dashboard, bot webhooks
app/     Svelte 5 + Vite: the Mini App (/mini/) and the dashboard (/dashboard/)
site/    Astro: the outer page, en and uk
deploy/  Docker Compose
```

## Run locally

Needs uv, Node 24 and Docker.

```
cp deploy/.env.example deploy/.env    # fill in the passwords
make install
make infra                            # postgres and redis
make api                              # http://127.0.0.1:8051/api/health
make app                              # http://127.0.0.1:4325/mini/?school=maple
make site                             # http://127.0.0.1:4324
make test
```
