"""FastAPI app. Run it with `python -m printing_api`."""

import asyncio
import contextlib
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from . import cleanup, config, outbox, pricing
from .db import SessionLocal, init_db
from .routes import admin, auth, chat, public

logging.basicConfig(level=config.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("printing_api.http")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if not config.JWT_SECRET:
        raise RuntimeError("Set JWT_SECRET in .env")
    init_db()
    with SessionLocal() as db, db.begin():
        if pricing.seed_samples(db):
            log.info("Loaded the sample materials and prices. Replace them on the admin page.")
    tasks = [asyncio.create_task(outbox.run_forever()), asyncio.create_task(cleanup.run_forever())]
    yield
    for task in tasks:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task


app = FastAPI(
    title="Cybergate Printing Order API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)


@app.middleware("http")
async def access_log(request: Request, call_next):
    """Log the method and the path and the status and the time. Never the query or the body.

    Phone numbers and email addresses never reach the logs (NFR-019 and ISD-023).
    The uvicorn access log is off because it prints the query string.
    """
    start = time.perf_counter()
    response = await call_next(request)
    log.info("%s %s %s %.0fms", request.method, request.url.path, response.status_code, (time.perf_counter() - start) * 1000)
    return response


@app.get("/api/health")
def health():
    return {"ok": True}


for module in (public, chat, auth, admin):
    app.include_router(module.router)
