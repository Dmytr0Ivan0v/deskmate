"""app: HTTP routes of the Deskmate API under /api."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from deskmate.config import School, load_config


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.config = load_config()
    yield


# no /docs: the API serves the apps of this project only
app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.get('/api/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@app.get('/api/schools')
def schools(request: Request) -> tuple[School, ...]:
    return request.app.state.config.schools
