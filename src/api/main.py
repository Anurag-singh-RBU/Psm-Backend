from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from sqlalchemy import text

from api.core.database import engine, session_factory
from api.core.redis import redis_client
from api.core.s3 import create_s3_client
from api.core.settings import get_settings
from api.dependencies.startup import initialize_username_bloom_filter
from api.workers.runner import OutboxWorkerRunner


@asynccontextmanager
async def lifespan(app: FastAPI):
    runner: OutboxWorkerRunner | None = None

    try:
        async with engine.connect() as db:
            await db.execute(text("SELECT 1"))

        await redis_client.ping()

        await initialize_username_bloom_filter()

        app.state.s3_client = create_s3_client()

        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0)) as http_client:
            app.state.http_client = http_client

            runner = OutboxWorkerRunner.create(
                session_factory=session_factory, http_client=http_client
            )

            runner.start()

            yield

    finally:
        if runner is not None:
            await runner.stop()

        if hasattr(app.state, "s3_client"):
            app.state.s3_client.close()

        await redis_client.aclose()
        await engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    prod_env = settings.app_env == "prod"

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=False,
        lifespan=lifespan,
        docs_url=None if prod_env else "/docs",
        redoc_url=None if prod_env else "/redoc",
        openapi_url=None if prod_env else "/openapi.json",
    )

    return app


app = create_app()
