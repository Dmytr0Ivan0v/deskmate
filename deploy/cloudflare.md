# Cloudflare and Telegram settings for deskmate.devspace.pp.ua

The zone `devspace.pp.ua` is shared with the portfolio and other projects: SSL/TLS (Full strict), security level, Bot Fight Mode and the one rate limit rule `zone flood` are set once for the whole zone. This file lists only what this host adds.

| Layer | Where | What it does |
|---|---|---|
| Cloudflare | edge | DDoS mitigation, bot checks, zone rate limit, TLS to the visitor and to Telegram |
| host nginx | server | accepts only Cloudflare addresses (`deploy/cloudflare.conf`, 403 otherwise), real visitor IP from `CF-Connecting-IP` |
| web container | Docker | per IP: pages 20/s, `/api` 10/s, a new guest 20/min, a sandbox 3/min, a test upload 10/min, a PDF 10/min, 3 open live logs; methods, body and timeout limits, CSP per part (`deploy/nginx/site.conf`) |
| API | Docker | the Telegram secret header and `initData` signature, 200 live sandboxes and 200 open live logs at once, upload size and format checks (`api/config.yaml`) |

## DNS

- `deskmate` -> the server, proxied (orange cloud), like the other subdomains. A grey record would reveal the origin IP.

## Speed and caching

- Rocket Loader off: it rewrites script tags, and the CSP only allows hashed inline scripts.
- HTML goes out with `Cache-Control: no-cache, no-transform`: no-transform keeps Bot Fight Mode from adding its inline script, which the CSP would block.
- `/api/` answers carry `Cache-Control: no-store`. The live log is a stream (`text/event-stream`), which Cloudflare passes through as it comes.

## Telegram webhooks and Bot Fight Mode

Telegram posts the updates of both bots to `https://deskmate.devspace.pp.ua/api/telegram/<bot id>` from `149.154.160.0/20` and `91.108.4.0/22` (https://core.telegram.org/bots/webhooks). Bot Fight Mode runs outside the WAF rules: on the Free plan no custom rule or page rule can skip it for one path.

`make prod-webhooks c=set` points both bots at the server. Then write `/start` to each bot and run `make prod-webhooks c=info`: it prints Telegram's last delivery error per bot.

- `last error: none` and the bot answers: nothing to do. So it was at the first deploy (2026-12-04), with Bot Fight Mode on.
- `403 Forbidden` or a challenge page: Bot Fight Mode stops Telegram. In order of preference:
  1. Security > WAF > Tools > IP Access rules, action Allow, for Telegram's addresses. A request an IP Access rule matches skips Bot Fight Mode. The rules take IPv4 ranges only as `/24` or `/16`, so the two ranges become 20 rules: `149.154.160.0/24` ... `149.154.175.0/24` and `91.108.4.0/24` ... `91.108.7.0/24`. Telegram may change the ranges; the page above lists them.
  2. Bot Fight Mode off for the zone. The other projects in the zone lose its bot checks too.
  3. Long polling instead of webhooks: no inbound calls at all, but one more process on the server.
