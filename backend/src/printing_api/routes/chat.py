"""The customer chat of the widget and the full order page (FR-001 to FR-032 and FR-060 to FR-068).

Customers have no login. POST /api/chats gives a random token. The widget keeps
it in localStorage and sends it in the X-Chat-Token header. The database keeps
only its sha256 hash. A wrong token gets the same 404 as a chat that does not exist.
"""

import json
import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, File, Header, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse
from langchain_core.callbacks import UsageMetadataCallbackHandler
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import agent, config, files, orders, outbox, pricing, prompts, usage
from ..db import SessionLocal, get_db, in_thread
from ..models import Chat, Message
from ..models import File as FileRow
from ..security import client_ip, limiter, new_token, sha256

router = APIRouter(prefix="/api", tags=["chat"])
log = logging.getLogger("printing_api.chat")


# ---------- Shapes ----------
class MessageIn(BaseModel):
    text: str = Field(default="", max_length=config.MAX_MESSAGE_CHARS)
    after_upload: bool = False  # answer the upload message that the upload route saved


class ConfirmIn(BaseModel):
    summary_id: str = Field(min_length=1, max_length=40)


class FormOrderIn(BaseModel):
    """The fallback order form (FR-060). Same fields as the chat."""

    file_ids: list[int] = Field(min_length=1, max_length=10)
    page_range: str = "all"
    material_id: int
    paper_size: str
    colour_mode: str
    sides: str = "single"
    binding: str = "none"
    copies: int
    customer_name: str
    phone: str
    email: str
    delivery_type: str
    address: str = ""
    required_date: str = ""
    confirm: bool = False  # false shows the estimate first. true places the order.


class MessageOut(BaseModel):
    id: int
    sender: str
    text: str
    cards: list
    created_at: datetime


# ---------- Helpers ----------
def chat_of(db: Session, token: str | None) -> Chat:
    chat = db.scalar(select(Chat).where(Chat.token_hash == sha256(token))) if token else None
    if chat is None:
        raise HTTPException(404, "chat_not_found")
    return chat


def token_header(x_chat_token: str | None = Header(default=None)) -> str | None:
    return x_chat_token


def sse(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


def chat_view(db: Session, chat: Chat) -> dict:
    rows = db.scalars(select(Message).where(Message.chat_id == chat.id).order_by(Message.id)).all()
    return {
        "session_id": chat.session_id,
        "messages": [MessageOut.model_validate(m, from_attributes=True).model_dump(mode="json") for m in rows],
        "state": orders.describe(db, chat),
        "privacy_note": prompts.PRIVACY_NOTE,
    }


# ---------- Chat ----------
@router.post("/chats", status_code=201)
def start_chat(request: Request, db: Session = Depends(get_db)):
    """Start a chat with the greeting and the three buttons (FR-007)."""
    if not limiter.allow(f"newchat:{client_ip(request)}", config.NEW_CHATS_PER_MINUTE):
        raise HTTPException(429, "too_many_requests")
    token = new_token()
    chat = Chat(session_id=str(uuid.uuid4()), token_hash=sha256(token), draft={})
    db.add(chat)
    db.flush()
    db.add(Message(chat_id=chat.id, sender="agent", text=prompts.GREETING, cards=[{"type": "choices", "options": prompts.GREETING_CHOICES}]))
    db.commit()
    return {"token": token, **chat_view(db, chat)}


@router.get("/chat")
def get_chat(token: str | None = Depends(token_header), db: Session = Depends(get_db)):
    return chat_view(db, chat_of(db, token))


@router.post("/chat/messages")
async def send_message(body: MessageIn, token: str | None = Depends(token_header)):
    """Save the message and stream the reply as server-sent events.

    Events: {"type": "text"} pieces, then {"type": "card"} for each card, then {"type": "done"}.
    When the LLM fails: {"type": "error", "error": "llm_failed"}. The widget then offers the order form (FR-060).
    """
    if not body.after_upload and not body.text.strip():
        raise HTTPException(422, "empty_message")

    def save_message() -> tuple[int, list[tuple[str, str]]]:
        with SessionLocal() as db, db.begin():
            chat = chat_of(db, token)
            if not limiter.allow(f"chat:{chat.id}", config.MESSAGES_PER_MINUTE):
                raise HTTPException(429, "too_many_messages")  # NFR-017
            if not body.after_upload:
                db.add(Message(chat_id=chat.id, sender="customer", text=body.text.strip(), cards=[]))
                db.flush()
            rows = db.scalars(
                select(Message).where(Message.chat_id == chat.id).order_by(Message.id.desc()).limit(config.HISTORY_LIMIT)
            ).all()[::-1]
            return chat.id, [(m.sender, m.text) for m in rows]

    chat_id, history = await in_thread(save_message)
    if await in_thread(usage.over_budget):
        raise HTTPException(503, "chat_unavailable")  # ISD-015. The widget shows the order form.
    messages = agent.to_history(history)
    if not messages or messages[-1].type != "human":
        raise HTTPException(409, "nothing_to_answer")
    return StreamingResponse(
        _reply_stream(chat_id, messages),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


async def _reply_stream(chat_id: int, messages: list):
    handler = UsageMetadataCallbackHandler()
    events: list[dict] = []
    text = ""
    run_config = {"callbacks": [handler], "recursion_limit": 14, "configurable": {"chat_id": chat_id, "events": events}}
    try:
        async for piece, meta in agent.get_graph().astream({"messages": messages}, run_config, stream_mode="messages"):
            if meta.get("langgraph_node") != "agent" or piece.type not in ("AIMessageChunk", "ai"):
                continue
            part = agent.text_of(piece)
            if part:
                text += part
                yield sse({"type": "text", "text": part})
    except Exception as exc:
        # Never log the message text or contact details (NFR-019).
        log.warning("Reply failed in chat %s: %s", chat_id, exc.__class__.__name__)
        await _record_usage(handler)
        outbox.kick()
        yield sse({"type": "error", "error": "llm_failed"})
        return

    if not text.strip() and not events:
        text = prompts.EMPTY_REPLY
        yield sse({"type": "text", "text": text})

    def save_reply() -> int:
        with SessionLocal() as db, db.begin():
            message = Message(chat_id=chat_id, sender="agent", text=text.strip(), cards=events)
            db.add(message)
            db.flush()
            return message.id

    message_id = await in_thread(save_reply)
    await _record_usage(handler)
    outbox.kick()  # a price check queued a lead event
    for card in events:
        yield sse({"type": "card", "card": card})
    yield sse({"type": "done", "message_id": message_id})


async def _record_usage(handler: UsageMetadataCallbackHandler) -> None:
    try:
        await in_thread(usage.record, dict(handler.usage_metadata))
    except Exception as exc:
        log.error("Could not record LLM usage: %s", exc.__class__.__name__)


# ---------- Upload (FR-026 to FR-032) ----------
@router.post("/chat/files", status_code=201)
async def upload_file(file: UploadFile = File(...), token: str | None = Depends(token_header)):
    def check_chat() -> int:
        with SessionLocal() as db:
            chat = chat_of(db, token)
            count = len(orders.chat_files(db, chat))
            if count >= config.MAX_FILES_PER_CHAT:
                raise HTTPException(400, "too_many_files")
            return chat.id

    chat_id = await in_thread(check_chat)
    if not limiter.allow(f"upload:{chat_id}", 10):
        raise HTTPException(429, "too_many_requests")
    data = await file.read(config.UPLOAD_MAX_MB * 1024 * 1024 + 1)
    name = files.clean_name(file.filename or "file")
    try:
        kind = files.check_upload(name, data)
        pages = await in_thread(files.count_pages, kind, data)
    except files.UploadError as exc:
        raise HTTPException(400, exc.code) from None
    storage = await in_thread(files.store, kind, data)

    def save() -> dict:
        with SessionLocal() as db, db.begin():
            chat = db.get(Chat, chat_id)
            row = FileRow(chat_id=chat.id, file_name=name, file_type=kind, size_bytes=len(data), page_count=pages, storage_path=storage)
            db.add(row)
            db.flush()
            draft = {} if (chat.draft or {}).get("order_no") else dict(chat.draft or {})
            ids = [i for i in draft.get("file_ids", []) if i != row.id] + [row.id]
            draft["file_ids"] = ids
            draft["page_range"] = "all"
            draft.pop("summary", None)
            chat.draft = draft
            card = {"type": "file", "file_id": row.id, "file_name": name, "page_count": pages}
            message = Message(chat_id=chat.id, sender="customer", text=f"I uploaded the file {name}.", cards=[card])
            db.add(message)
            db.flush()
            return {"message": MessageOut.model_validate(message, from_attributes=True).model_dump(mode="json"), **card}

    return await in_thread(save)


# ---------- Confirm (FR-019) ----------
@router.post("/chat/confirm", status_code=201)
def confirm_order(body: ConfirmIn, token: str | None = Depends(token_header), db: Session = Depends(get_db)):
    """Create the order from the summary card the customer saw. Only this route creates a chat order."""
    chat = chat_of(db, token)
    draft = dict(chat.draft or {})
    summary = draft.get("summary")
    if draft.get("order_no"):
        raise HTTPException(409, "order_already_placed")
    if not summary or summary.get("id") != body.summary_id:
        raise HTTPException(409, "summary_out_of_date")  # a detail changed after the card was shown
    try:
        fresh = orders.make_summary(db, draft)  # files may have expired. A material may be off now.
    except (orders.FieldError, pricing.PriceError):
        raise HTTPException(409, "summary_out_of_date") from None
    order = orders.create_order(db, chat, summary["details"], fresh["breakdown"], "chat")
    db.add(Message(chat_id=chat.id, sender="customer", text="Confirm order", cards=[]))
    card = {"type": "order", "order": orders.order_card(order)}
    reply = prompts.ORDER_DONE.format(order_no=order.order_no, email=order.email)
    db.add(Message(chat_id=chat.id, sender="agent", text=reply, cards=[card]))
    chat.draft = {"order_no": order.order_no}
    db.commit()
    outbox.kick()
    return {"text": reply, "card": card}


# ---------- Fallback order form (FR-060 and FR-061) ----------
@router.post("/chat/form-order")
def form_order(body: FormOrderIn, token: str | None = Depends(token_header), db: Session = Depends(get_db)):
    """The same checks and the same create_order() and the same n8n event as the chat."""
    chat = chat_of(db, token)
    if not limiter.allow(f"form:{chat.id}", 20):
        raise HTTPException(429, "too_many_requests")
    if (chat.draft or {}).get("order_no"):
        raise HTTPException(409, "order_already_placed")
    fields = body.model_dump(exclude={"confirm"})
    if fields["delivery_type"] != "delivery":
        fields.pop("address")
    draft, _saved, errors = orders.apply_changes(db, chat, {"mode": "order"}, fields)
    need = orders.missing(db, draft, "order")
    if errors or need:
        for field in need:
            errors.setdefault(field, f"Give {orders.FIELD_NAMES[field]}.")
        raise HTTPException(422, {"code": "invalid_order", "errors": errors})
    try:
        summary = orders.make_summary(db, draft)
    except (orders.FieldError, pricing.PriceError) as exc:
        raise HTTPException(422, {"code": "invalid_order", "errors": {"form": str(exc)}}) from None
    if not body.confirm:
        return {"breakdown": summary["breakdown"]}
    order = orders.create_order(db, chat, summary["details"], summary["breakdown"], "form")
    card = {"type": "order", "order": orders.order_card(order)}
    reply = prompts.ORDER_DONE.format(order_no=order.order_no, email=order.email)
    db.add(Message(chat_id=chat.id, sender="agent", text=reply, cards=[card]))
    chat.draft = {"order_no": order.order_no}
    db.commit()
    outbox.kick()
    return {"text": reply, "card": card}
