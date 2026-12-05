# Deskmate

A demo of the Telegram bot platform I built for language schools. The code of the original is closed; this one is open.

Two made-up schools, Maple English School and Harbor Language Studio, each with its own bot, on one server.
A student takes a level test in the bot's Mini App and gets a PDF. On the teacher's side, a visitor gets a school
of their own for an hour, with groups, students and results.

Live: https://deskmate.devspace.pp.ua

## Layout

```
api/     FastAPI: JSON API for the Mini App and the dashboard, bot webhooks
app/     Svelte 5 + Vite: the Mini App (/mini/) and the dashboard (/dashboard/)
site/    Astro: the outer page, en and uk: the live log, the schools with QR codes, the apps in frames
deploy/  Docker Compose for development and production, nginx, Cloudflare notes
```

## Run locally

Needs uv, Node 24 and Docker.

```
cp deploy/.env.example deploy/.env    # fill in the passwords
make install
make infra                            # postgres and redis
make migrate seed                     # tables, two schools, the level test and the decks
make api                              # http://127.0.0.1:8051/api/health
make app                              # http://127.0.0.1:4325/mini/?school=maple and /dashboard/
make site                             # http://localhost:4324, with the apps of make app in its frames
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

## Dashboard

The dashboard has no sign-up: one button makes a sandbox school that lives for an hour
(`sandbox` in [api/config.yaml](api/config.yaml)). It comes with made-up groups and students
([api/content/sandbox.yaml](api/content/sandbox.yaml)) and the visitor's own results: if they took the test
in this browser, their attempts are copied in. The teacher moves students between groups, downloads
their PDFs and uploads a new test as `.txt`; the sandbox has its own student link, so a test taken there
shows up in the dashboard.

A browser teaches only the sandbox it made. Every row of a school is deleted with it (`ON DELETE CASCADE`);
a background task in the API deletes expired sandboxes and guests idle for a week.

## Flashcards

Every school starts with five ready decks, one per level from A1 to C1
([api/content/decks.yaml](api/content/decks.yaml)). I chose the words; the backs and the audio were made
once by [api/scripts/make_decks.py](api/scripts/make_decks.py) (`make decks`): `gpt-6-luna` wrote an English
definition and a Ukrainian translation for each word, `gpt-4o-mini-tts` read each word to an mp3 in
`app/public/audio/`. I checked the result by hand; the app itself calls no model. The Mini App says the voice is
AI-generated. A teacher adds a deck in the sandbox as lines of `word - meaning`; those cards are read
by the student's browser. What a student knows stays in their app.

## Live log

The terminal on the outer page shows what the server does for every visitor, as it happens:
`harbor  answer 7/15 -> postgres`, `sandbox  deck add -> 3 cards`. A line names the school and the step,
never a person: no names, no Telegram ids, no message text, no sandbox slugs
([api/src/deskmate/events.py](api/src/deskmate/events.py)).

Each step adds a line to a Redis stream capped at 200 lines. One background task in the API reads the stream
and hands each line to every open page over Server-Sent Events, so a visitor costs a queue, not a Redis
connection. A new page gets the last 20 lines; a page that lost the connection names the last line it has
(`Last-Event-ID`) and gets only the ones it missed.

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
The PDF with the result uses [Inter](https://github.com/rsms/inter) (SIL Open Font License, `api/fonts/OFL.txt`):
Regular and Bold, made once from the variable font by `api/scripts/make_fonts.py`.

## Production

One `docker compose` stack: nginx with the outer page and the apps, the API, a one-shot migration with the seed,
PostgreSQL and Redis. Every container has a memory limit, 592 MB in all (the API takes about 240 MB idle,
most of it aiogram's Bot API types). The web container listens on 127.0.0.1 only; the host nginx with TLS
sits in front of it, and Cloudflare in front of that.

```
make prod                       # build and start; migrations and the two schools included
make prod-webhooks c=set        # both bots -> PUBLIC_URL
make e2e                        # the stack in a browser: console, CSP, a 400 px phone, axe in both themes
```

The container nginx ([deploy/nginx/site.conf](deploy/nginx/site.conf)) sets a CSP per part: the outer page
can't be framed, the Mini App can be framed by the outer page and Telegram Web, the dashboard by the outer page only.
It also limits requests per IP: new guests, sandboxes, uploads and PDFs much slower than pages.
Host and Cloudflare settings: [deploy/host-nginx.conf.example](deploy/host-nginx.conf.example),
[deploy/cloudflare.md](deploy/cloudflare.md).

