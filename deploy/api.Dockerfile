FROM ghcr.io/astral-sh/uv:0.12.15 AS uv

FROM python:3.14-slim
COPY --from=uv /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv UV_PYTHON_DOWNLOADS=never
WORKDIR /deskmate/api
COPY api/pyproject.toml api/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
# the code, config.yaml, content/ (the level test, the decks, the sandbox data), fonts/ for the PDFs, migrations/
COPY api/ ./
RUN uv sync --locked --no-dev && useradd --system --no-create-home --uid 10001 api
USER api
EXPOSE 8000
# one worker: the sandbox sweeper and the event relay run once per process;
# open event streams would hold a stop forever, so uvicorn closes them after 3 s and the browsers reconnect
CMD ["/opt/venv/bin/uvicorn", "deskmate.app:app", "--host", "0.0.0.0", "--port", "8000", \
     "--proxy-headers", "--forwarded-allow-ips", "*", "--no-server-header", \
     "--limit-concurrency", "320", "--timeout-keep-alive", "5", "--timeout-graceful-shutdown", "3"]
