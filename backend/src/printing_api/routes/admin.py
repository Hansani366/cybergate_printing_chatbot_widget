"""Admin pages (FR-050 to FR-059).

Printing staff: orders and files and status. Admin: also materials and prices
and staff accounts and the usage report.
"""

from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import config, orders, outbox, pricing
from ..db import get_db
from ..models import (
    ORDER_STATUSES,
    ROLES,
    Extra,
    File,
    Material,
    Message,
    Order,
    OrderFile,
    Price,
    Staff,
    UsageCost,
    aware,
    utcnow,
)
from ..security import current_staff, hash_password, require_admin
from .auth import staff_out
from .public import send_file

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ---------- Shapes ----------
class StatusIn(BaseModel):
    status: str


class MaterialIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    gsm: int = Field(ge=1, le=1000)
    sizes: list[str] = Field(min_length=1)
    is_active: bool = True
    price_colour_lkr: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    price_bw_lkr: Decimal = Field(ge=0, max_digits=10, decimal_places=2)


class MaterialPatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    gsm: int | None = Field(default=None, ge=1, le=1000)
    sizes: list[str] | None = None
    is_active: bool | None = None


class PriceIn(BaseModel):
    material_id: int
    colour_mode: str
    price_per_page_lkr: Decimal = Field(ge=0, max_digits=10, decimal_places=2)


class ExtraIn(BaseModel):
    code: str
    price_lkr: Decimal = Field(ge=0, max_digits=10, decimal_places=2)


class StaffIn(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    role: str = "staff"
    password: str = Field(min_length=10, max_length=72)


class StaffPatch(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    role: str | None = None
    is_active: bool | None = None
    password: str | None = Field(default=None, min_length=10, max_length=72)


SIZES = ("A5", "A4", "A3")


def clean_sizes(sizes: list[str]) -> list[str]:
    out = []
    for size in sizes:
        size = size.strip().upper()
        if size not in SIZES:
            raise HTTPException(422, "invalid_size")
        if size not in out:
            out.append(size)
    return out


# ---------- Orders ----------
def order_row(order: Order) -> dict:
    card = orders.order_card(order)
    return {"id": order.id, "source": order.source, **card}


@router.get("/orders")
def list_orders(
    status: str = "",
    date_from: date | None = None,
    date_to: date | None = None,
    _staff: Staff = Depends(current_staff),
    db: Session = Depends(get_db),
):
    """Newest first (FR-051). Filter by status and date (FR-057)."""
    tz = ZoneInfo(config.TIMEZONE)
    stmt = select(Order)
    if status:
        stmt = stmt.where(Order.status == status)
    if date_from:
        stmt = stmt.where(Order.created_at >= datetime.combine(date_from, time.min, tz).astimezone(UTC))
    if date_to:
        stmt = stmt.where(Order.created_at < datetime.combine(date_to + timedelta(days=1), time.min, tz).astimezone(UTC))
    rows = db.scalars(stmt.order_by(Order.id.desc()).limit(500)).all()
    return [order_row(o) for o in rows]


@router.get("/orders/{order_id}")
def get_order(order_id: int, _staff: Staff = Depends(current_staff), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "order_not_found")
    file_rows = db.execute(
        select(File, OrderFile.page_range).join(OrderFile, OrderFile.file_id == File.id).where(OrderFile.order_id == order.id)
    ).all()
    chat = []
    if order.chat_id:
        chat = [
            {"sender": m.sender, "text": m.text, "created_at": m.created_at}
            for m in db.scalars(select(Message).where(Message.chat_id == order.chat_id).order_by(Message.id))
        ]  # FR-058
    return {
        **order_row(order),
        "statuses": list(ORDER_STATUSES),
        "breakdown": order.breakdown,
        "files": [
            {"id": f.id, "file_name": f.file_name, "file_type": f.file_type, "page_count": f.page_count, "page_range": r, "deleted": f.deleted_at is not None}
            for f, r in file_rows
        ],
        "chat": chat,
    }


@router.patch("/orders/{order_id}")
def change_status(order_id: int, body: StatusIn, _staff: Staff = Depends(current_staff), db: Session = Depends(get_db)):
    """FR-053. n8n updates the sheet and emails the customer when the order is Ready (FR-049)."""
    if body.status not in ORDER_STATUSES:
        raise HTTPException(422, "invalid_status")
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "order_not_found")
    if order.status != body.status:
        order.status = body.status
        order.status_changed_at = utcnow()
        order.closed_at = utcnow() if body.status in ("Completed", "Cancelled") else None
        db.flush()
        orders.enqueue(db, "order.status_changed", orders.status_event(db, order))
    db.commit()
    outbox.kick()
    return order_row(order)


@router.get("/files/{file_id}/download")
def staff_download(file_id: int, _staff: Staff = Depends(current_staff), db: Session = Depends(get_db)):
    return send_file(db, file_id)


# ---------- Materials and prices (admin only) ----------
def material_rows(db: Session) -> list[dict]:
    prices = {(p.material_id, p.colour_mode): pricing.money(Decimal(p.price_per_page_lkr)) for p in db.scalars(select(Price))}
    return [
        {
            "id": m.id,
            "name": m.name,
            "gsm": m.gsm,
            "sizes": m.sizes,
            "is_active": m.is_active,
            "price_colour_lkr": prices.get((m.id, "colour")),
            "price_bw_lkr": prices.get((m.id, "bw")),
        }
        for m in db.scalars(select(Material).order_by(Material.id))
    ]


@router.get("/materials")
def list_materials(_admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    extras = [
        {"code": e.code, "name": e.name, "unit": e.unit, "price_lkr": pricing.money(Decimal(e.price_lkr))}
        for e in db.scalars(select(Extra).order_by(Extra.code))
    ]
    return {"materials": material_rows(db), "extras": extras, "sizes": list(SIZES)}


@router.post("/materials", status_code=201)
def add_material(body: MaterialIn, _admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    if db.scalar(select(Material).where(func.lower(Material.name) == body.name.strip().lower())):
        raise HTTPException(409, "material_exists")
    material = Material(name=body.name.strip(), gsm=body.gsm, sizes=clean_sizes(body.sizes), is_active=body.is_active)
    db.add(material)
    db.flush()
    db.add(Price(material_id=material.id, colour_mode="colour", price_per_page_lkr=body.price_colour_lkr))
    db.add(Price(material_id=material.id, colour_mode="bw", price_per_page_lkr=body.price_bw_lkr))
    db.commit()
    return {"id": material.id}


@router.patch("/materials/{material_id}")
def edit_material(material_id: int, body: MaterialPatch, _admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    """Edit or turn off a material (FR-054). A material is never deleted. Old orders keep its name."""
    material = db.get(Material, material_id)
    if material is None:
        raise HTTPException(404, "material_not_found")
    if body.name is not None:
        material.name = body.name.strip()
    if body.gsm is not None:
        material.gsm = body.gsm
    if body.sizes is not None:
        material.sizes = clean_sizes(body.sizes)
    if body.is_active is not None:
        material.is_active = body.is_active
    db.commit()
    return {"ok": True}


@router.put("/prices")
def set_price(body: PriceIn, _admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    """FR-055. New chats and price checks use the new price at once (TC-019)."""
    if body.colour_mode not in pricing.COLOUR_NAMES:
        raise HTTPException(422, "invalid_colour_mode")
    if db.get(Material, body.material_id) is None:
        raise HTTPException(404, "material_not_found")
    row = db.scalar(select(Price).where(Price.material_id == body.material_id, Price.colour_mode == body.colour_mode))
    if row is None:
        row = Price(material_id=body.material_id, colour_mode=body.colour_mode)
        db.add(row)
    row.price_per_page_lkr = body.price_per_page_lkr
    row.updated_at = utcnow()
    db.commit()
    return {"ok": True}


@router.put("/extras")
def set_extra(body: ExtraIn, _admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    extra = db.get(Extra, body.code)
    if extra is None:
        raise HTTPException(404, "extra_not_found")
    extra.price_lkr = body.price_lkr
    extra.updated_at = utcnow()
    db.commit()
    return {"ok": True}


# ---------- Staff accounts (admin only, FR-056) ----------
@router.get("/staff")
def list_staff(_admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    return [staff_out(s) for s in db.scalars(select(Staff).order_by(Staff.id))]


@router.post("/staff", status_code=201)
def add_staff(body: StaffIn, _admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    if body.role not in ROLES:
        raise HTTPException(422, "invalid_role")
    if db.scalar(select(Staff).where(Staff.email == body.email.lower())):
        raise HTTPException(409, "email_exists")
    staff = Staff(email=body.email.lower(), full_name=body.full_name.strip(), role=body.role, password_hash=hash_password(body.password))
    db.add(staff)
    db.commit()
    return staff_out(staff)


@router.patch("/staff/{staff_id}")
def edit_staff(staff_id: int, body: StaffPatch, admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    staff = db.get(Staff, staff_id)
    if staff is None:
        raise HTTPException(404, "staff_not_found")
    if staff.id == admin.id and (body.is_active is False or (body.role and body.role != "admin")):
        raise HTTPException(409, "cannot_change_own_account")  # the last admin must not lock everyone out
    if body.role is not None:
        if body.role not in ROLES:
            raise HTTPException(422, "invalid_role")
        staff.role = body.role
    if body.full_name is not None:
        staff.full_name = body.full_name.strip()
    if body.is_active is not None:
        staff.is_active = body.is_active
    if body.password is not None:
        staff.password_hash = hash_password(body.password)
    db.commit()
    return staff_out(staff)


# ---------- Usage report (admin only, FR-059) ----------
@router.get("/usage")
def usage_report(days: int = 30, _admin: Staff = Depends(require_admin), db: Session = Depends(get_db)):
    tz = ZoneInfo(config.TIMEZONE)
    start = datetime.now(tz).date() - timedelta(days=max(1, min(days, 365)) - 1)
    costs = {u.date: u for u in db.scalars(select(UsageCost).where(UsageCost.date >= start))}
    counts: dict[date, int] = {}
    for created in db.scalars(select(Order.created_at).where(Order.created_at >= datetime.combine(start, time.min, tz).astimezone(UTC))):
        day = aware(created).astimezone(tz).date()
        counts[day] = counts.get(day, 0) + 1
    rows = []
    for i in range((datetime.now(tz).date() - start).days, -1, -1):
        day = start + timedelta(days=i)
        cost = costs.get(day)
        rows.append(
            {
                "date": day.strftime("%d-%m-%Y"),
                "orders": counts.get(day, 0),
                "tokens_in": cost.tokens_in if cost else 0,
                "tokens_out": cost.tokens_out if cost else 0,
                "cost_usd": round(cost.cost_usd, 4) if cost else 0.0,
            }
        )
    return {"days": rows, "daily_limit_usd": config.DAILY_COST_LIMIT_USD}
