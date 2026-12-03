"""Routes with no login: options, price calculator, order status and signed file links."""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import config, files, orders, pricing
from ..db import get_db
from ..models import Extra, Material
from ..models import File as FileRow
from ..security import client_ip, limiter

router = APIRouter(prefix="/api", tags=["public"])


class PriceIn(BaseModel):
    material_id: int
    colour_mode: str
    pages: int = Field(ge=1, le=5000)
    copies: int = Field(ge=1)
    sides: str = "single"
    binding: str = "none"


class StatusIn(BaseModel):
    order_no: str = Field(min_length=4, max_length=20)
    phone: str = Field(min_length=9, max_length=20)


@router.get("/options")
def options(db: Session = Depends(get_db)):
    """Active materials and the choices for the calculator and the order form."""
    materials = db.scalars(select(Material).where(Material.is_active.is_(True)).order_by(Material.id)).all()
    extras = {e.code: e.name for e in db.scalars(select(Extra))}
    return {
        "materials": [{"id": m.id, "name": m.name, "gsm": m.gsm, "sizes": m.sizes} for m in materials],
        "colour_modes": [{"value": k, "label": v} for k, v in pricing.COLOUR_NAMES.items()],
        "sides": [{"value": k, "label": v} for k, v in pricing.SIDE_NAMES.items()],
        "bindings": [{"value": k, "label": extras.get(k, v) if k != "none" else v} for k, v in pricing.BINDING_NAMES.items()],
        "max_copies": config.MAX_COPIES,
        "upload_max_mb": config.UPLOAD_MAX_MB,
    }


@router.post("/price")
def price(body: PriceIn, request: Request, db: Session = Depends(get_db)):
    """The price calculator of the full order page. It works without the LLM (FR-069)."""
    if not limiter.allow(f"price:{client_ip(request)}", 60):
        raise HTTPException(429, "too_many_requests")
    if body.copies > config.MAX_COPIES:
        raise HTTPException(422, "too_many_copies")
    try:
        return pricing.estimate(db, body.material_id, body.colour_mode, body.pages, body.copies, body.sides, body.binding)
    except pricing.PriceError as exc:
        raise HTTPException(422, exc.code) from None


@router.post("/orders/status")
def order_status(body: StatusIn, request: Request, db: Session = Depends(get_db)):
    """The status only when the order number and the phone match (FR-047 and ISD-011)."""
    if not limiter.allow(f"status:{client_ip(request)}", config.STATUS_CHECKS_PER_MINUTE):
        raise HTTPException(429, "too_many_requests")
    order = orders.find_order(db, body.order_no, body.phone)
    if order is None:
        raise HTTPException(404, "order_not_found")
    return {"order_no": order.order_no, "status": order.status, "created_at": orders.order_card(order)["created_at"]}


@router.get("/files/{file_id}/download")
def signed_download(file_id: int, expires: int, sig: str, db: Session = Depends(get_db)):
    """The link in the n8n email. It works for FILE_LINK_DAYS days (NFR-014)."""
    if not files.link_is_valid(file_id, expires, sig):
        raise HTTPException(403, "link_expired")
    return send_file(db, file_id)


def send_file(db: Session, file_id: int) -> FileResponse:
    row = db.get(FileRow, file_id)
    if row is None or row.deleted_at is not None:
        raise HTTPException(404, "file_not_found")
    try:
        path = files.path_of(row.storage_path)
    except files.UploadError:
        raise HTTPException(404, "file_not_found") from None
    if not path.exists():
        raise HTTPException(404, "file_not_found")
    return FileResponse(path, filename=row.file_name, headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store"})
