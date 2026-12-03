"""The n8n outbox (FR-039 and FR-045 and NFR-011)."""

import httpx
import pytest
from sqlalchemy import select

from printing_api import config, outbox
from printing_api.db import SessionLocal
from printing_api.models import Outbox


@pytest.fixture
def events(monkeypatch):
    monkeypatch.setattr(config, "N8N_WEBHOOK_URL", "https://n8n.example.lk/webhook/printing")
    monkeypatch.setattr(config, "N8N_WEBHOOK_SECRET", "hook-secret")
    with SessionLocal() as db, db.begin():
        for i in range(3):
            db.add(Outbox(event="lead.updated", payload={"event": "lead.updated", "n": i}))


def rows() -> list[Outbox]:
    with SessionLocal() as db:
        return list(db.scalars(select(Outbox).order_by(Outbox.id)))


async def no_sleep(_s):
    return None


async def test_sends_in_order_with_the_secret(events):
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["X-Webhook-Secret"] == "hook-secret"
        seen.append(request.read())
        return httpx.Response(200)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        assert await outbox.process_once(client, no_sleep) == 3
    assert [b'"n": 0' in s or b'"n":0' in s for s in seen] == [True, False, False]
    assert all(r.sent_at is not None for r in rows())


async def test_n8n_down_keeps_events_and_sends_later(events):  # TC-023
    calls = {"n": 0}

    def down(request):
        calls["n"] += 1
        raise httpx.ConnectError("refused")

    async with httpx.AsyncClient(transport=httpx.MockTransport(down)) as client:
        assert await outbox.process_once(client, no_sleep) == 0
    assert calls["n"] == config.N8N_RETRIES  # three tries for the first event, then stop (FR-045)
    assert all(r.sent_at is None for r in rows())

    async with httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200))) as client:
        assert await outbox.process_once(client, no_sleep) == 3


async def test_refused_event_is_kept_for_a_person(events):
    def handler(request):
        return httpx.Response(400) if b'"n": 1' in request.read() or b'"n":1' in request.read() else httpx.Response(200)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        assert await outbox.process_once(client, no_sleep) == 2
    states = [(r.sent_at is not None, r.failed) for r in rows()]
    assert states == [(True, False), (False, True), (True, False)]


async def test_no_webhook_url_sends_nothing(monkeypatch):
    monkeypatch.setattr(config, "N8N_WEBHOOK_URL", "")
    assert await outbox.process_once() == 0
