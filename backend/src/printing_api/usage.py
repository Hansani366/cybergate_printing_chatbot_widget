"""Daily record of LLM tokens and cost (FR-059 and ISD-015)."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from . import config
from .db import SessionLocal, is_postgres
from .models import UsageCost


def today() -> date:
    return datetime.now(ZoneInfo(config.TIMEZONE)).date()


def cost_of(usage_by_model: dict[str, dict]) -> tuple[int, int, float]:
    tokens_in = sum(int(u.get("input_tokens", 0)) for u in usage_by_model.values())
    tokens_out = sum(int(u.get("output_tokens", 0)) for u in usage_by_model.values())
    cost = (tokens_in * config.LLM_PRICE_IN + tokens_out * config.LLM_PRICE_OUT) / 1_000_000
    return tokens_in, tokens_out, cost


def record(usage_by_model: dict[str, dict]) -> None:
    """Add the tokens and cost of one reply to the row of today."""
    tokens_in, tokens_out, cost = cost_of(usage_by_model)
    if tokens_in == 0 and tokens_out == 0:
        return
    insert = pg_insert if is_postgres() else sqlite_insert
    stmt = insert(UsageCost).values(date=today(), tokens_in=tokens_in, tokens_out=tokens_out, cost_usd=cost)
    stmt = stmt.on_conflict_do_update(
        index_elements=[UsageCost.date],
        set_={
            "tokens_in": UsageCost.tokens_in + tokens_in,
            "tokens_out": UsageCost.tokens_out + tokens_out,
            "cost_usd": UsageCost.cost_usd + cost,
        },
    )
    with SessionLocal() as db, db.begin():
        db.execute(stmt)


def cost_today() -> float:
    with SessionLocal() as db:
        return float(db.scalar(select(UsageCost.cost_usd).where(UsageCost.date == today())) or 0.0)


def over_budget() -> bool:
    """The chat stops for the day when the cost passes DAILY_COST_LIMIT_USD.

    The widget then shows the order form. This is a second guard next to the
    spend limit in Google AI Studio (ISD-015).
    """
    return config.DAILY_COST_LIMIT_USD > 0 and cost_today() >= config.DAILY_COST_LIMIT_USD
