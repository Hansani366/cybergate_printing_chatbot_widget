"""Send queued events to the n8n webhook (FR-039 and FR-045 and NFR-011).

Events go in id order. So the leads sheet sees a price check before the order
of the same chat. Each event gets N8N_RETRIES tries with a short wait between
them. If n8n is still down the worker stops and tries again after
OUTBOX_INTERVAL_S seconds. No order is lost because the order is already in
PostgreSQL.

n8n answers at once ("respond immediately"). So a failed Google Sheets or Gmail
node does not come back here. The Error Trigger branch of the n8n workflow emails the Tech Lead (FR-044).
"""

import asyncio
import logging

import httpx
from sqlalchemy import select

from . import config
from .db import SessionLocal, in_thread
from .models import Outbox, utcnow

log = logging.getLogger("printing_api.outbox")
RETRY_WAITS_S = (1, 2, 4)
_worker: tuple[asyncio.AbstractEventLoop, asyncio.Event] | None = None


def kick() -> None:
    """Wake the worker after a commit that queued an event. Safe to call from any thread."""
    if _worker is None:
        return
    loop, wake = _worker
    try:
        loop.call_soon_threadsafe(wake.set)
    except RuntimeError:
        pass  # the loop has closed


def _pending(limit: int = 50) -> list[tuple[int, dict]]:
    with SessionLocal() as db:
        rows = db.scalars(
            select(Outbox).where(Outbox.sent_at.is_(None), Outbox.failed.is_(False)).order_by(Outbox.id).limit(limit)
        ).all()
        return [(r.id, r.payload) for r in rows]


def _mark(event_id: int, ok: bool, attempts: int, error: str = "", failed: bool = False) -> None:
    with SessionLocal() as db, db.begin():
        row = db.get(Outbox, event_id)
        row.attempts += attempts
        row.last_error = error[:200]
        if ok:
            row.sent_at = utcnow()
        if failed:
            row.failed = True


async def _post(client: httpx.AsyncClient, payload: dict) -> httpx.Response:
    headers = {"X-Webhook-Secret": config.N8N_WEBHOOK_SECRET} if config.N8N_WEBHOOK_SECRET else {}
    return await client.post(config.N8N_WEBHOOK_URL, json=payload, headers=headers, timeout=config.N8N_TIMEOUT_S)


async def process_once(client: httpx.AsyncClient | None = None, sleep=asyncio.sleep) -> int:
    """Send pending events. Return the number sent. Stop at the first event that n8n does not take."""
    if not config.N8N_WEBHOOK_URL:
        return 0
    own = client is None
    client = client or httpx.AsyncClient()
    sent = 0
    try:
        for event_id, payload in await in_thread(_pending):
            error = ""
            for attempt in range(1, config.N8N_RETRIES + 1):
                try:
                    res = await _post(client, payload)
                except httpx.HTTPError as exc:
                    error = exc.__class__.__name__
                else:
                    if res.status_code < 300:
                        await in_thread(_mark, event_id, True, attempt)
                        sent += 1
                        break
                    error = f"HTTP {res.status_code}"
                    if 400 <= res.status_code < 500 and res.status_code not in (404, 408, 429):
                        # n8n refused the event itself. Keep it for a person and go on.
                        await in_thread(_mark, event_id, False, attempt, error, True)
                        log.error("n8n refused outbox event %s: %s", event_id, error)
                        break
                if attempt < config.N8N_RETRIES:
                    await sleep(RETRY_WAITS_S[min(attempt - 1, len(RETRY_WAITS_S) - 1)])
            else:
                await in_thread(_mark, event_id, False, config.N8N_RETRIES, error)
                log.warning("n8n did not take outbox event %s (%s). It will be sent again later.", event_id, error)
                return sent
    finally:
        if own:
            await client.aclose()
    return sent


async def run_forever() -> None:
    """Started by main.py. Wakes on kick() or every OUTBOX_INTERVAL_S seconds."""
    global _worker
    wake = asyncio.Event()
    _worker = (asyncio.get_running_loop(), wake)
    async with httpx.AsyncClient() as client:
        while True:
            try:
                await process_once(client)
            except Exception as exc:  # keep the worker alive
                log.error("Outbox worker error: %s", exc.__class__.__name__)
            try:
                await asyncio.wait_for(wake.wait(), timeout=config.OUTBOX_INTERVAL_S)
            except TimeoutError:
                pass
            wake.clear()
