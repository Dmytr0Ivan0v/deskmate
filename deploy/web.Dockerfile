FROM node:24.22-alpine AS site
WORKDIR /deskmate/site
COPY site/package.json site/package-lock.json site/.npmrc ./
RUN npm ci
COPY site/ ./
RUN npm run build

FROM node:24.22-alpine AS app
WORKDIR /deskmate/app
COPY app/package.json app/package-lock.json app/.npmrc ./
RUN npm ci
COPY app/ ./
RUN npm run build

FROM nginx:1.30-alpine AS web
# one root: the site at /, the apps at /mini/ and /dashboard/ with their /assets/ and /audio/
COPY --from=site /deskmate/site/dist /usr/share/nginx/html
COPY --from=app /deskmate/app/dist /usr/share/nginx/html
# .gz next to each text file for gzip_static; fonts and mp3 are compressed already
RUN find /usr/share/nginx/html -type f -size +1k \( -name '*.html' -o -name '*.js' -o -name '*.css' -o -name '*.svg' \) \
    -exec gzip -9 -k {} +
COPY deploy/nginx/site.conf /etc/nginx/conf.d/default.conf
COPY deploy/nginx/headers.conf deploy/nginx/api-proxy.conf /etc/nginx/snippets/
