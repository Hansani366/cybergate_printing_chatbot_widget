"""The order draft, the checks, leads and order creation.

The code owns the order state. The LLM only reads the customer's words and
asks the code to save fields. The code checks every value. The chat agent and
the fallback form both create orders through `create_order()` (FR-061).

Draft keys (chats.draft):
    mode            order or price_check
    file_ids        uploaded files in this order (FR-032)
    page_range      "all" or a range such as "1-10, 15" (one file only)
    pages           pages for a price check with no file (FR-063)
    material_id paper_size colour_mode sides binding copies
    customer_name phone email delivery_type address required_date
    summary         the summary card the customer may confirm (FR-018)
"""

import re
import secrets
from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from email_validator import EmailNotValidError, validate_email
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config, files, pricing
from .models import Chat, File, Lead, Material, Order, OrderFile, Outbox, aware, utcnow

ORDER_FIELDS = (
    "file_ids",
    "material_id",
    "paper_size",
    "colour_mode",
    "copies",
    "customer_name",
    "phone",
    "email",
    "delivery_type",
)
PRICE_FIELDS = ("material_id", "colour_mode", "pages", "copies")
CONTACT_FIELDS = ("customer_name", "phone", "email")
FIELD_NAMES = {
    "file_ids": "the document to print",
    "material_id": "the paper (material)",
    "paper_size": "the paper size",
    "colour_mode": "colour or black and white",
    "copies": "the number of copies",
    "pages": "the number of pages",
    "customer_name": "the customer name",
    "phone": "the phone number",
    "email": "the email address",
    "delivery_type": "pickup or delivery",
    "address": "the delivery address",
}


class FieldError(Exception):
    pass


# ---------- Small helpers ----------
def local_now() -> datetime:
    return datetime.now(ZoneInfo(config.TIMEZONE))


def parse_page_range(text: str, max_pages: int) -> int:
    """Count the pages in "all" or "1-10, 15". Every page must be inside the document (FR-031)."""
    text = (text or "").strip().lower()
    if text in ("", "all", "all pages"):
        return max_pages
    pages: set[int] = set()
    for part in re.split(r"[,\s]+(?=\d)", text):
        part = part.strip().replace(" ", "")
        if not part:
            continue
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not match:
            raise FieldError("Write the page range like 1-10 or 1-5, 8.")
        start = int(match.group(1))
        end = int(match.group(2) or start)
        if start < 1 or end < start:
            raise FieldError("The page range is not valid.")
        if end > max_pages:
            raise FieldError(f"The document has only {max_pages} pages. Choose pages from 1 to {max_pages}.")
        pages.update(range(start, end + 1))
    if not pages:
        raise FieldError("The page range is not valid.")
    return len(pages)


def normalise_phone(value: str) -> str:
    """Sri Lankan numbers as 0XXXXXXXXX. Also accept +94 and 94."""
    digits = re.sub(r"[\s\-()]", "", str(value))
    if digits.startswith("+94"):
        digits = "0" + digits[3:]
    elif digits.startswith("94") and len(digits) == 11:
        digits = "0" + digits[2:]
    if not re.fullmatch(r"0\d{9}", digits):
        raise FieldError("The phone number must have 10 digits such as 0771234567.")
    return digits


def chat_files(db: Session, chat: Chat) -> list[File]:
    return list(db.scalars(select(File).where(File.chat_id == chat.id, File.deleted_at.is_(None)).order_by(File.id)))


def order_files(db: Session, draft: dict) -> list[File]:
    ids = draft.get("file_ids") or []
    if not ids:
        return []
    rows = db.scalars(select(File).where(File.id.in_(ids), File.deleted_at.is_(None))).all()
    return sorted(rows, key=lambda f: ids.index(f.id))


def pages_of(db: Session, draft: dict) -> int | None:
    """Pages to print: from the files when there are files. Else the pages of a price check."""
    found = order_files(db, draft)
    if found:
        if len(found) == 1:
            return parse_page_range(draft.get("page_range") or "all", found[0].page_count)
        return sum(f.page_count for f in found)
    return draft.get("pages")


# ---------- Checking one field ----------
def check_field(db: Session, chat: Chat | None, draft: dict, name: str, value):
    """Return the clean value or raise FieldError with a short message for the customer."""
    if name == "mode":
        if value not in ("order", "price_check"):
            raise FieldError("Mode is order or price_check.")
        return value
    if name == "file_ids":
        ids = [int(v) for v in (value if isinstance(value, list) else [value])]
        own = {f.id for f in chat_files(db, chat)} if chat else set()
        if not ids or any(i not in own for i in ids):
            raise FieldError("Upload the document in this chat first.")
        return ids
    if name == "page_range":
        found = order_files(db, {**draft})
        text = str(value).strip()
        if len(found) > 1 and text.lower() not in ("all", "all pages"):
            raise FieldError("A page range works with one file only. Print all pages of each file or upload one file.")
        if found:
            parse_page_range(text, found[0].page_count)
        return text or "all"
    if name == "pages":
        pages = int(value)
        if not 1 <= pages <= 5000:
            raise FieldError("The number of pages must be from 1 to 5000.")
        return pages
    if name == "material_id":
        material = db.get(Material, int(value))
        if material is None or not material.is_active:
            raise FieldError("That paper is not available. Use list_materials for the papers we have.")
        return material.id
    if name == "paper_size":
        size = str(value).strip().upper()
        material = db.get(Material, draft["material_id"]) if draft.get("material_id") else None
        sizes = material.sizes if material else ["A4", "A3", "A5"]
        if size not in sizes:
            raise FieldError(f"This paper comes in {' or '.join(sizes)}.")
        return size
    if name == "colour_mode":
        mode = {"color": "colour", "black and white": "bw", "black_and_white": "bw", "b&w": "bw"}.get(str(value).lower(), str(value).lower())
        if mode not in pricing.COLOUR_NAMES:
            raise FieldError("Colour mode is colour or bw.")
        return mode
    if name == "sides":
        if value not in pricing.SIDE_NAMES:
            raise FieldError("Sides is single or double.")
        return value
    if name == "binding":
        if value not in pricing.BINDING_NAMES:
            raise FieldError("Binding is none or stapling or spiral.")
        return value
    if name == "copies":
        copies = int(value)
        if not 1 <= copies <= config.MAX_COPIES:
            raise FieldError(f"We take 1 to {config.MAX_COPIES} copies in one order. Call the printing team for more.")
        return copies
    if name == "customer_name":
        text = " ".join(str(value).split())
        if not 2 <= len(text) <= 120:
            raise FieldError("Give a name with 2 to 120 letters.")
        return text
    if name == "phone":
        return normalise_phone(value)
    if name == "email":
        try:
            return validate_email(str(value).strip(), check_deliverability=False).normalized
        except EmailNotValidError:
            raise FieldError("The email address is not valid.") from None
    if name == "delivery_type":
        if value not in ("pickup", "delivery"):
            raise FieldError("Delivery type is pickup or delivery.")
        return value
    if name == "address":
        text = " ".join(str(value).split())
        if not 10 <= len(text) <= 300:
            raise FieldError("Give the full delivery address.")
        return text
    if name == "required_date":
        text = str(value).strip()
        try:
            day = datetime.strptime(text, "%d-%m-%Y").date() if re.fullmatch(r"\d{2}-\d{2}-\d{4}", text) else date.fromisoformat(text)
        except ValueError:
            raise FieldError("Give the date as dd-mm-yyyy.") from None
        if day < local_now().date():
            raise FieldError("The date must be today or later.")
        return day.isoformat()
    raise FieldError(f"Unknown field {name}.")


FIELD_ORDER = (
    "mode", "file_ids", "page_range", "pages", "material_id", "paper_size", "colour_mode", "sides",
    "binding", "copies", "customer_name", "phone", "email", "delivery_type", "address", "required_date",
)


def apply_changes(db: Session, chat: Chat | None, draft: dict, changes: dict) -> tuple[dict, list[str], dict[str, str]]:
    """Check and save the given fields in a copy of the draft.

    Returns the new draft and the saved field names and the errors by field.
    A saved change removes the summary card. So an old card cannot be confirmed.
    """
    new = dict(draft)
    saved: list[str] = []
    errors: dict[str, str] = {}
    for name in FIELD_ORDER:
        if name not in changes or changes[name] is None or changes[name] == "":
            continue
        try:
            new[name] = check_field(db, chat, new, name, changes[name])
            saved.append(name)
        except (FieldError, ValueError, TypeError) as exc:
            errors[name] = str(exc) if isinstance(exc, FieldError) else f"The value for {FIELD_NAMES.get(name, name)} is not valid."
    if "material_id" in saved and new.get("paper_size"):
        material = db.get(Material, new["material_id"])
        if material and new["paper_size"] not in material.sizes:
            new.pop("paper_size")  # ask again for a size this paper has
    if "file_ids" in saved and "page_range" not in saved:
        new["page_range"] = "all"
    if new.get("delivery_type") == "pickup":
        new.pop("address", None)
    if saved:
        new.pop("summary", None)
    return new, saved, errors


def missing(db: Session, draft: dict, mode: str) -> list[str]:
    if mode == "price_check":
        need = [f for f in PRICE_FIELDS if f != "pages" and not draft.get(f)]
        if not draft.get("file_ids") and not draft.get("pages"):
            need.append("pages")
        return need
    need = [f for f in ORDER_FIELDS if not draft.get(f)]
    if draft.get("delivery_type") == "delivery" and not draft.get("address"):
        need.append("address")
    return need


def describe(db: Session, chat: Chat) -> dict:
    """The state of the order for the prompt and the API."""
    draft = chat.draft or {}
    material = db.get(Material, draft["material_id"]) if draft.get("material_id") else None
    try:
        pages = pages_of(db, draft)
    except FieldError:
        pages = None
    return {
        "mode": draft.get("mode"),
        "files": [
            {"file_id": f.id, "file_name": f.file_name, "page_count": f.page_count, "in_order": f.id in (draft.get("file_ids") or [])}
            for f in chat_files(db, chat)
        ],
        "page_range": draft.get("page_range"),
        "pages_to_print": pages,
        "material": {"id": material.id, "name": material.name, "sizes": material.sizes} if material else None,
        "paper_size": draft.get("paper_size"),
        "colour_mode": draft.get("colour_mode"),
        "sides": draft.get("sides", "single"),
        "binding": draft.get("binding", "none"),
        "copies": draft.get("copies"),
        "customer_name": draft.get("customer_name"),
        "phone": draft.get("phone"),
        "email": draft.get("email"),
        "delivery_type": draft.get("delivery_type"),
        "address": draft.get("address"),
        "required_date": draft.get("required_date"),
        "missing_for_order": [FIELD_NAMES[f] for f in missing(db, draft, "order")],
        "missing_for_price_check": [FIELD_NAMES[f] for f in missing(db, draft, "price_check")],
        "summary_shown": bool(draft.get("summary")),
        "order_no": draft.get("order_no"),
    }


# ---------- Estimates ----------
def breakdown_for(db: Session, draft: dict, colour_mode: str | None = None) -> dict:
    pages = pages_of(db, draft)
    return pricing.estimate(
        db,
        draft["material_id"],
        colour_mode or draft["colour_mode"],
        pages,
        draft["copies"],
        draft.get("sides", "single"),
        draft.get("binding", "none"),
    )


def details_for_summary(db: Session, draft: dict) -> dict:
    found = order_files(db, draft)
    return {
        "files": [{"file_id": f.id, "file_name": f.file_name, "page_count": f.page_count} for f in found],
        "page_range": draft.get("page_range") or "all",
        "material_id": draft["material_id"],
        "paper_size": draft["paper_size"],
        "colour_mode": draft["colour_mode"],
        "sides": draft.get("sides", "single"),
        "binding": draft.get("binding", "none"),
        "copies": draft["copies"],
        "customer_name": draft["customer_name"],
        "phone": draft["phone"],
        "email": draft["email"],
        "delivery_type": draft["delivery_type"],
        "address": draft.get("address", ""),
        "required_date": draft.get("required_date"),
    }


def make_summary(db: Session, draft: dict) -> dict:
    """The summary card (FR-018). Raises FieldError when a detail is missing (FR-017)."""
    need = missing(db, draft, "order")
    if need:
        raise FieldError("Still needed: " + "; ".join(FIELD_NAMES[f] for f in need) + ".")
    breakdown = breakdown_for(db, draft)
    breakdown["note"] = pricing.SUMMARY_NOTE
    return {"id": secrets.token_hex(8), "details": details_for_summary(db, draft), "breakdown": breakdown}


# ---------- Leads (FR-071 to FR-079) ----------
def lead_of(db: Session, chat_id: int) -> Lead | None:
    return db.scalar(select(Lead).where(Lead.chat_id == chat_id))


def record_price_check(db: Session, chat: Chat, breakdown: dict) -> Lead:
    """One lead for each chat. A new price check updates the same lead (FR-073)."""
    lead = lead_of(db, chat.id)
    if lead is None:
        lead = Lead(chat_id=chat.id, status="unconverted")
        db.add(lead)
    if lead.status == "unconverted":
        draft = chat.draft or {}
        lead.material_id = breakdown["material_id"]
        lead.material_name = breakdown["material"]
        lead.colour_mode = breakdown["colour_mode"]
        lead.pages = breakdown["pages"]
        lead.copies = breakdown["copies"]
        lead.estimate_lkr = Decimal(breakdown["total_lkr"])
        for field in CONTACT_FIELDS:
            if draft.get(field):
                setattr(lead, field, draft[field])
        db.flush()
        enqueue(db, "lead.updated", {"sheet_row": sheet_row(db, lead)})
    return lead


def update_lead_contact(db: Session, chat: Chat) -> None:
    """Contact details given after a price check go on the same lead (FR-077)."""
    lead = lead_of(db, chat.id)
    if lead is None or lead.status != "unconverted":
        return
    draft = chat.draft or {}
    changed = False
    for field in CONTACT_FIELDS:
        if draft.get(field) and getattr(lead, field) != draft[field]:
            setattr(lead, field, draft[field])
            changed = True
    if changed:
        db.flush()
        enqueue(db, "lead.updated", {"sheet_row": sheet_row(db, lead)})


def sheet_row(db: Session, lead: Lead, order: Order | None = None) -> dict:
    """The columns of FR-040A. n8n writes them to the leads sheet as they are."""
    if order is None and lead.order_id:
        order = db.get(Order, lead.order_id)
    tz = ZoneInfo(config.TIMEZONE)
    links = []
    if order is not None:
        for file in db.scalars(select(File).join(OrderFile, OrderFile.file_id == File.id).where(OrderFile.order_id == order.id)):
            links.append(files.signed_link(file.id))
    return {
        "Lead ID": f"L-{lead.id:05d}",
        "Lead status": "Converted" if lead.status == "converted" else "Unconverted",
        "Date": aware(lead.created_at).astimezone(tz).strftime("%d-%m-%Y %H:%M"),
        "Customer name": lead.customer_name,
        "Phone": lead.phone,
        "Email": lead.email,
        "Material": lead.material_name,
        "Colour mode": pricing.COLOUR_NAMES.get(lead.colour_mode, ""),
        "Pages": lead.pages,
        "Copies": lead.copies,
        "Estimate (LKR)": pricing.money(Decimal(lead.estimate_lkr)),
        "Order number": order.order_no if order else "",
        "File link": "\n".join(links),
        "Order status": order.status if order else "",
        "Converted at": aware(lead.converted_at).astimezone(tz).strftime("%d-%m-%Y %H:%M") if lead.converted_at else "",
    }


# ---------- Orders (FR-038 and FR-039) ----------
def rule_flags(order: Order) -> list[str]:
    """Simple checks next to the AI check in n8n (FR-043). The AI node sees them too."""
    flags = []
    if order.pages * order.copies >= 20000:
        flags.append(f"Very large job: {order.pages * order.copies} printed pages.")
    if order.copies >= 500:
        flags.append(f"Many copies: {order.copies}.")
    if Decimal(order.estimate_lkr) >= Decimal("100000"):
        flags.append(f"High estimate: LKR {pricing.money(Decimal(order.estimate_lkr))}.")
    return flags


def create_order(db: Session, chat: Chat, details: dict, breakdown: dict, source: str) -> Order:
    """Save the order and convert the lead and queue the n8n event in one transaction.

    The order is saved before n8n hears of it (FR-039 and ISD-013).
    """
    material = db.get(Material, details["material_id"])
    order = Order(
        chat_id=chat.id,
        source=source,
        customer_name=details["customer_name"],
        phone=details["phone"],
        email=details["email"],
        material_id=details["material_id"],
        material_name=material.name if material else breakdown["material"],
        paper_size=details["paper_size"],
        colour_mode=details["colour_mode"],
        pages=breakdown["pages"],
        copies=details["copies"],
        sides=details["sides"],
        binding=details["binding"],
        estimate_lkr=Decimal(breakdown["total_lkr"]),
        breakdown=breakdown,
        delivery_type=details["delivery_type"],
        address=details.get("address") or "",
        required_date=date.fromisoformat(details["required_date"]) if details.get("required_date") else None,
        status="Received",
    )
    db.add(order)
    db.flush()
    order.order_no = f"CP-{local_now().year}-{order.id:04d}"
    for item in details["files"]:
        page_range = details["page_range"] if len(details["files"]) == 1 else "all"
        db.add(OrderFile(order_id=order.id, file_id=item["file_id"], page_range=page_range))
    chat.order_id = order.id

    lead = lead_of(db, chat.id)
    if lead is None:  # an order with no price check is a new converted lead (FR-075)
        lead = Lead(chat_id=chat.id)
        db.add(lead)
    lead.status = "converted"
    lead.converted_at = utcnow()  # FR-076
    lead.order_id = order.id
    lead.customer_name, lead.phone, lead.email = order.customer_name, order.phone, order.email
    lead.material_id, lead.material_name = order.material_id, order.material_name
    lead.colour_mode, lead.pages, lead.copies, lead.estimate_lkr = order.colour_mode, order.pages, order.copies, order.estimate_lkr
    db.flush()
    enqueue(db, "order.created", order_event(db, order, lead))
    return order


def order_event(db: Session, order: Order, lead: Lead) -> dict:
    file_rows = db.execute(
        select(File, OrderFile.page_range).join(OrderFile, OrderFile.file_id == File.id).where(OrderFile.order_id == order.id)
    ).all()
    return {
        "sheet_row": sheet_row(db, lead, order),
        "order": order_card(order),
        "files": [
            {"file_name": f.file_name, "page_count": f.page_count, "page_range": r, "link": files.signed_link(f.id)}
            for f, r in file_rows
        ],
        "rule_flags": rule_flags(order),
        "team_email": config.PRINTING_TEAM_EMAIL,
    }


def order_card(order: Order) -> dict:
    return {
        "order_no": order.order_no,
        "status": order.status,
        "customer_name": order.customer_name,
        "phone": order.phone,
        "email": order.email,
        "material": order.material_name,
        "paper_size": order.paper_size,
        "colour_mode": pricing.COLOUR_NAMES[order.colour_mode],
        "sides": pricing.SIDE_NAMES[order.sides],
        "binding": pricing.BINDING_NAMES[order.binding],
        "pages": order.pages,
        "copies": order.copies,
        "estimate_lkr": pricing.money(Decimal(order.estimate_lkr)),
        "delivery_type": order.delivery_type,
        "address": order.address,
        "required_date": order.required_date.strftime("%d-%m-%Y") if order.required_date else "",
        "created_at": aware(order.created_at).astimezone(ZoneInfo(config.TIMEZONE)).strftime("%d-%m-%Y %H:%M"),
        "payment": "Pay at pickup or by bank transfer.",
    }


def status_event(db: Session, order: Order) -> dict:
    lead = db.scalar(select(Lead).where(Lead.order_id == order.id))
    return {
        "sheet_row": sheet_row(db, lead, order) if lead else None,
        "order_no": order.order_no,
        "status": order.status,
        "customer_name": order.customer_name,
        "email": order.email,
        "delivery_type": order.delivery_type,
    }


def find_order(db: Session, order_no: str, phone: str) -> Order | None:
    """Return the order only when the number and the phone match (FR-047 and ISD-011)."""
    try:
        phone = normalise_phone(phone)
    except FieldError:
        return None
    order = db.scalar(select(Order).where(Order.order_no == order_no.strip().upper()))
    if order is None or order.phone != phone:
        return None
    return order


# ---------- Outbox ----------
def enqueue(db: Session, event: str, payload: dict) -> None:
    """Queue an event for n8n in the same transaction as the change.

    outbox.kick() after the commit sends it at once.
    """
    db.add(Outbox(event=event, payload={"event": event, **payload}))
