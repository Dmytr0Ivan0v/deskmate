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
make migrate seed                     # tables, two schools, the level test
make api                              # http://127.0.0.1:8051/api/health
make app                              # http://127.0.0.1:4325/mini/?school=maple
make site                             # http://127.0.0.1:4324
make test
```

## Telegram

Each school has its own bot; both are served by one process and one aiogram Dispatcher.
Telegram posts updates to `/api/telegram/{bot_id}` with a secret header; the bot id tells the school.
A message to a bot makes the sender a student of that school and gets a button that opens the Mini App.

Inside Telegram the Mini App sends its `initData` with every request. The API checks the HMAC
with the token of the school's own bot, so data signed by the other school's bot is refused.
At the end of the test the PDF goes to the chat with the bot. Outside Telegram the same app works
in a browser, with a cookie for a guest student, and the PDF is a download.

```
make webhooks c=set      # both bots -> PUBLIC_URL/api/telegram/{bot_id}
make webhooks c=info     # what Telegram sees, with the last delivery error
```

## Level test

The test is a `.txt` file, the same format a teacher uploads in the dashboard
([api/content/level-test.txt](api/content/level-test.txt)):

```
Name: Level test
Question: My sister ___ a teacher.
Answer: A. am
Answer: B. is
Answer: C. are
Answer: D. be
Correct: B
```

The level comes from the share of right answers (`levels` in [api/config.yaml](api/config.yaml)):
for 15 questions, A2 from 4 right, B1 from 7, B2 from 10, C1 from 13.
The PDF with the result uses [Inter](https://github.com/rsms/inter) (SIL Open Font License, `api/fonts/OFL.txt`).
