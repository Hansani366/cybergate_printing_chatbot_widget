"""Tables from SRS section 3.5.

Added to the SRS tables:
- chats.token_hash and chats.draft: the customer has no login. The widget keeps a
  random token. The draft holds the order details that the code has checked.
- messages.card: the order summary card or the price card or the buttons of a reply.
- files.uploaded_at and files.deleted_at: for the 30-day delete rule (ISD-008).
- extras: the double-sided and binding prices (FR-037).
- orders: size and binding and required date and file link fields of FR-022 to FR-025.
- outbox: events for n8n. They wait here when n8n is down (NFR-011).
"""

from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base

ROLES = ("staff", "admin")
COLOUR_MODES = ("colour", "bw")
ORDER_STATUSES = ("Received", "Printing", "Ready", "Completed", "Cancelled")  # FR-048
Money = Numeric(12, 2)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def aware(value: datetime) -> datetime:
    """SQLite gives back times without a zone. They are UTC. PostgreSQL keeps the zone."""
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


class Chat(Base):
    __tablename__ = "chats"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(String(36), unique=True)  # shown to staff. Not a secret.
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)  # sha256 of the widget token
    draft: Mapped[dict] = mapped_column(JSON, default=dict)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id", ondelete="SET NULL"), nullable=True)


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id", ondelete="CASCADE"), index=True)
    sender: Mapped[str] = mapped_column(String(10))  # customer or agent
    text: Mapped[str] = mapped_column(Text, default="")
    cards: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class File(Base):
    __tablename__ = "files"

    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id", ondelete="CASCADE"), index=True)
    file_name: Mapped[str] = mapped_column(String(200))  # cleaned name. Data, not instructions (ISD-009).
    file_type: Mapped[str] = mapped_column(String(10))  # pdf or docx or jpg or png
    size_bytes: Mapped[int] = mapped_column(Integer)
    page_count: Mapped[int] = mapped_column(Integer)
    storage_path: Mapped[str] = mapped_column(String(300))  # a random name inside UPLOAD_DIR
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    gsm: Mapped[int] = mapped_column(Integer)
    sizes: Mapped[list] = mapped_column(JSON, default=list)  # for example ["A4", "A3"]
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Price(Base):
    __tablename__ = "prices"
    __table_args__ = (UniqueConstraint("material_id", "colour_mode", name="uq_prices_material_mode"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id", ondelete="CASCADE"), index=True)
    colour_mode: Mapped[str] = mapped_column(String(6))  # colour or bw
    price_per_page_lkr: Mapped[Decimal] = mapped_column(Money)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Extra(Base):
    """Prices added on top of the page price (FR-037)."""

    __tablename__ = "extras"

    code: Mapped[str] = mapped_column(String(20), primary_key=True)  # double_sided or stapling or spiral
    name: Mapped[str] = mapped_column(String(60))
    unit: Mapped[str] = mapped_column(String(10))  # per_page or per_copy
    price_lkr: Mapped[Decimal] = mapped_column(Money)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_no: Mapped[str | None] = mapped_column(String(20), unique=True, nullable=True)
    chat_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    source: Mapped[str] = mapped_column(String(10), default="chat")  # chat or form (FR-061)
    customer_name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(20), index=True)
    email: Mapped[str] = mapped_column(String(254))
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"))
    material_name: Mapped[str] = mapped_column(String(120))  # kept even if the material changes later
    paper_size: Mapped[str] = mapped_column(String(10))
    colour_mode: Mapped[str] = mapped_column(String(6))
    pages: Mapped[int] = mapped_column(Integer)
    copies: Mapped[int] = mapped_column(Integer)
    sides: Mapped[str] = mapped_column(String(6))  # single or double
    binding: Mapped[str] = mapped_column(String(20))  # none or stapling or spiral
    estimate_lkr: Mapped[Decimal] = mapped_column(Money)
    breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    delivery_type: Mapped[str] = mapped_column(String(10))  # pickup or delivery
    address: Mapped[str] = mapped_column(Text, default="")
    required_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="Received")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    status_changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)  # Completed or Cancelled


class OrderFile(Base):
    __tablename__ = "order_files"

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("files.id", ondelete="CASCADE"), primary_key=True)
    page_range: Mapped[str] = mapped_column(String(40), default="all")


class Lead(Base):
    """One lead per chat (FR-073). Only n8n writes it to the leads sheet (NFR-020A)."""

    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id", ondelete="CASCADE"), unique=True)
    status: Mapped[str] = mapped_column(String(12), default="unconverted")  # unconverted or converted
    customer_name: Mapped[str] = mapped_column(String(120), default="")
    phone: Mapped[str] = mapped_column(String(20), default="")
    email: Mapped[str] = mapped_column(String(254), default="")
    material_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    material_name: Mapped[str] = mapped_column(String(120), default="")
    colour_mode: Mapped[str] = mapped_column(String(6), default="")
    pages: Mapped[int] = mapped_column(Integer, default=0)
    copies: Mapped[int] = mapped_column(Integer, default=0)
    estimate_lkr: Mapped[Decimal] = mapped_column(Money, default=Decimal("0"))
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    converted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Staff(Base):
    __tablename__ = "staff"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), default="")
    password_hash: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(10))  # staff or admin
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UsageCost(Base):
    __tablename__ = "usage_costs"

    date: Mapped[date] = mapped_column(Date, primary_key=True)
    tokens_in: Mapped[int] = mapped_column(Integer, default=0)
    tokens_out: Mapped[int] = mapped_column(Integer, default=0)
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0)


class Outbox(Base):
    """An event for the n8n webhook. Sent in id order. It stays here while n8n is down."""

    __tablename__ = "outbox"

    id: Mapped[int] = mapped_column(primary_key=True)
    event: Mapped[str] = mapped_column(String(30))  # lead.updated or order.created or order.status_changed
    payload: Mapped[dict] = mapped_column(JSON)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    failed: Mapped[bool] = mapped_column(Boolean, default=False)  # n8n refused it. A person must check it.
    last_error: Mapped[str] = mapped_column(String(200), default="")
