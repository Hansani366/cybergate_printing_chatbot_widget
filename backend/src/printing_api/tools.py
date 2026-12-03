"""The function tools of the agent (SRS section 3.9.4).

Each tool gets the chat id and an event list from the run config. A tool that
shows something on screen adds a card to the event list. routes/chat.py sends
the cards to the widget after the tools step.

| SRS tool           | Tools here                                   |
| ------------------ | -------------------------------------------- |
| list_materials     | list_materials, offer_choices                |
| get_file_info      | get_file_info                                |
| calculate_estimate | calculate_estimate, show_order_summary       |
| create_order       | none: the "Confirm order" button (see below) |
| get_order_status   | get_order_status                             |

The agent has no create_order tool. The order is created only when the customer
presses "Confirm order" on the summary card (FR-019 and ISD-021). So a prompt
injection cannot place an order.
"""

import json
from typing import Literal

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from sqlalchemy import select

from . import orders, pricing
from .db import SessionLocal
from .models import Chat, Material


def _ctx(config: RunnableConfig) -> tuple[int, list]:
    conf = config.get("configurable", {})
    return conf["chat_id"], conf["events"]


def _dump(value) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def _materials(db) -> list[Material]:
    return list(db.scalars(select(Material).where(Material.is_active.is_(True)).order_by(Material.id)))


CHOICES = {
    "colour_mode": [("Colour", "Colour"), ("Black and white", "Black and white")],
    "sides": [("Single-sided", "Single-sided"), ("Double-sided", "Double-sided")],
    "binding": [("No binding", "No binding"), ("Stapling", "Stapling"), ("Spiral binding", "Spiral binding")],
    "delivery_type": [("Pickup", "I will pick it up."), ("Delivery", "Please deliver it.")],
    "page_choice": [("All pages", "Print all pages."), ("Some pages", "I want only some pages.")],
    "contact": [("Skip", "Skip. I do not want to leave contact details.")],
    "main_menu": [
        ("Place an order", "I want to place an order."),
        ("Check price", "I want to check a price."),
        ("Check my order", "I want to check my order."),
    ],
    "confirm_pages": [("Yes, that is right", "Yes, the page count is right."), ("No", "No, the page count is wrong.")],
}


@tool
def list_materials(config: RunnableConfig) -> str:
    """List the papers (materials) we have now with their ids and sizes. Call it before you save a material."""
    with SessionLocal() as db:
        return _dump([{"material_id": m.id, "name": m.name, "gsm": m.gsm, "sizes": m.sizes} for m in _materials(db)])


@tool
def get_file_info(config: RunnableConfig) -> str:
    """Get the name and page count of each file the customer uploaded in this chat."""
    chat_id, _ = _ctx(config)
    with SessionLocal() as db:
        chat = db.get(Chat, chat_id)
        return _dump(orders.describe(db, chat)["files"])


@tool
def offer_choices(
    kind: Literal["material", "paper_size", "colour_mode", "sides", "binding", "delivery_type", "page_choice", "confirm_pages", "contact", "main_menu"],
    config: RunnableConfig,
) -> str:
    """Show answer buttons under your next reply. The customer may still type."""
    chat_id, events = _ctx(config)
    with SessionLocal() as db:
        if kind == "material":
            options = [(m.name, m.name) for m in _materials(db)]
        elif kind == "paper_size":
            chat = db.get(Chat, chat_id)
            material = db.get(Material, (chat.draft or {}).get("material_id") or 0)
            options = [(s, s) for s in (material.sizes if material else ["A4", "A3", "A5"])]
        else:
            options = CHOICES[kind]
    events.append({"type": "choices", "options": [{"label": label, "send": send} for label, send in options]})
    return "The buttons will show under your reply."


@tool
def save_order_details(
    config: RunnableConfig,
    mode: Literal["order", "price_check"] | None = None,
    file_ids: list[int] | None = None,
    page_range: str | None = None,
    pages: int | None = None,
    material_id: int | None = None,
    paper_size: str | None = None,
    colour_mode: Literal["colour", "bw"] | None = None,
    sides: Literal["single", "double"] | None = None,
    binding: Literal["none", "stapling", "spiral"] | None = None,
    copies: int | None = None,
    customer_name: str | None = None,
    phone: str | None = None,
    email: str | None = None,
    delivery_type: Literal["pickup", "delivery"] | None = None,
    address: str | None = None,
    required_date: str | None = None,
) -> str:
    """Save the details the customer gave. Pass only the details from the customer's words.

    page_range is "all" or a range such as "1-10". pages is only for a price check with no file.
    file_ids are the ids of uploaded files from the order state.
    required_date is dd-mm-yyyy. The code checks every value and returns errors and the missing details.
    """
    chat_id, _ = _ctx(config)
    changes = {k: v for k, v in locals().items() if k not in ("config", "chat_id", "_") and v is not None}
    with SessionLocal() as db, db.begin():
        chat = db.get(Chat, chat_id)
        draft = dict(chat.draft or {})
        if draft.get("order_no") and changes.get("mode") == "order":
            draft = {}  # a new order in the same chat
        draft, saved, errors = orders.apply_changes(db, chat, draft, changes)
        chat.draft = draft
        db.flush()
        if any(f in saved for f in orders.CONTACT_FIELDS):
            orders.update_lead_contact(db, chat)
        state = orders.describe(db, chat)
    mode = draft.get("mode") or "order"
    return _dump(
        {
            "saved": saved,
            "errors": errors,
            "missing": state["missing_for_price_check"] if mode == "price_check" else state["missing_for_order"],
            "pages_to_print": state["pages_to_print"],
        }
    )


@tool
def calculate_estimate(config: RunnableConfig, compare_colour_modes: bool = False) -> str:
    """Work out the price of the saved details and show the price card. Use it for a price check.

    Set compare_colour_modes true when the customer asks to compare colour and black and white.
    """
    chat_id, events = _ctx(config)
    with SessionLocal() as db, db.begin():
        chat = db.get(Chat, chat_id)
        draft = chat.draft or {}
        need = orders.missing(db, draft, "price_check")
        if need:
            return _dump({"error": "Still needed: " + "; ".join(orders.FIELD_NAMES[f] for f in need)})
        try:
            breakdown = orders.breakdown_for(db, draft)
            other = None
            if compare_colour_modes:
                other = orders.breakdown_for(db, draft, "bw" if draft["colour_mode"] == "colour" else "colour")
        except (pricing.PriceError, orders.FieldError) as exc:
            return _dump({"error": str(exc)})
        orders.record_price_check(db, chat, breakdown)  # FR-071 to FR-073
    events.append({"type": "price", "breakdown": breakdown, "compare": other})
    result = {"total_lkr": breakdown["total_lkr"], "shown_on_card": True}
    if other:
        result["other_total_lkr"] = other["total_lkr"]
        result["other_colour_mode"] = other["colour_name"]
    return _dump(result)


@tool
def show_order_summary(config: RunnableConfig) -> str:
    """Show the order summary card with the estimate and the "Confirm order" button. Call it when nothing is missing."""
    chat_id, events = _ctx(config)
    with SessionLocal() as db, db.begin():
        chat = db.get(Chat, chat_id)
        draft = dict(chat.draft or {})
        try:
            summary = orders.make_summary(db, draft)
        except (orders.FieldError, pricing.PriceError) as exc:
            return _dump({"error": str(exc)})
        draft["mode"] = "order"
        draft["summary"] = summary
        chat.draft = draft
    events.append({"type": "summary", "summary": summary})
    return _dump({"shown_on_card": True, "total_lkr": summary["breakdown"]["total_lkr"], "next": "Ask the customer to check the card and press Confirm order."})


@tool
def get_order_status(order_no: str, phone: str, config: RunnableConfig) -> str:
    """Get the status of an order. The order number and the phone number must both match."""
    _, events = _ctx(config)
    with SessionLocal() as db:
        order = orders.find_order(db, order_no, phone)
        if order is None:
            return _dump({"error": "No order matches this order number and phone number."})
        card = {"order_no": order.order_no, "status": order.status, "created_at": orders.order_card(order)["created_at"]}
    events.append({"type": "status", **card})
    return _dump(card)


TOOLS = [list_materials, get_file_info, offer_choices, save_order_details, calculate_estimate, show_order_summary, get_order_status]
