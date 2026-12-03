"""The price estimate (FR-033 to FR-037 and FR-064 to FR-066).

Orders and price checks and the price calculator all use `estimate()`. The LLM
never works out a price (FR-035 and ISD-020). It calls a tool that calls this.

    total = pages x copies x price per page
          + pages x copies x double-sided price (when double-sided)
          + copies x binding price (when bound)
"""

from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Extra, Material, Price

ESTIMATE_NOTE = "This is an estimate. Final price is confirmed by the printing team."  # FR-065
SUMMARY_NOTE = "Final price is confirmed by the printing team."  # FR-036
COLOUR_NAMES = {"colour": "Colour", "bw": "Black and white"}
SIDE_NAMES = {"single": "Single-sided", "double": "Double-sided"}
BINDING_NAMES = {"none": "No binding", "stapling": "Stapling", "spiral": "Spiral binding"}

# Test values from SRS section 3.9.3. The printing team sends the real list (ISD "Fake" group).
SAMPLE_MATERIALS = [
    # name, gsm, sizes, colour price, black and white price
    ("80 gsm bond paper", 80, ["A4", "A3", "A5"], "25.00", "5.00"),
    ("100 gsm bond paper", 100, ["A4", "A3"], "30.00", "8.00"),
    ("Glossy art paper", 150, ["A4", "A3"], "60.00", "35.00"),
    ("Matte art paper", 150, ["A4", "A3"], "60.00", "35.00"),
    ("Art board", 250, ["A4", "A3"], "90.00", "60.00"),
    ("Sticker paper", 80, ["A4"], "80.00", "50.00"),
]
SAMPLE_EXTRAS = [
    ("double_sided", "Double-sided printing", "per_page", "1.00"),
    ("stapling", "Stapling", "per_copy", "20.00"),
    ("spiral", "Spiral binding", "per_copy", "150.00"),
]


class PriceError(Exception):
    """code is an error code for the API and the agent."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def estimate(
    db: Session,
    material_id: int,
    colour_mode: str,
    pages: int,
    copies: int,
    sides: str = "single",
    binding: str = "none",
) -> dict:
    """Return the breakdown. Amounts are strings in LKR with two decimals."""
    material = db.get(Material, material_id)
    if material is None or not material.is_active:
        raise PriceError("material_not_available")
    if colour_mode not in COLOUR_NAMES:
        raise PriceError("invalid_colour_mode")
    if sides not in SIDE_NAMES:
        raise PriceError("invalid_sides")
    if binding not in BINDING_NAMES:
        raise PriceError("invalid_binding")
    if pages < 1 or copies < 1:
        raise PriceError("invalid_quantity")
    price = db.scalar(select(Price).where(Price.material_id == material_id, Price.colour_mode == colour_mode))
    if price is None:
        raise PriceError("no_price_for_material")

    per_page = Decimal(price.price_per_page_lkr)
    printed = pages * copies
    page_total = per_page * printed
    extras: list[dict] = []
    wanted = (["double_sided"] if sides == "double" else []) + ([binding] if binding != "none" else [])
    for code in wanted:
        extra = db.get(Extra, code)
        if extra is None:
            raise PriceError("no_price_for_extra")
        count = printed if extra.unit == "per_page" else copies
        amount = Decimal(extra.price_lkr) * count
        unit = "page" if extra.unit == "per_page" else "copy"
        extras.append(
            {
                "code": code,
                "name": extra.name,
                "detail": f"{count} x LKR {money(Decimal(extra.price_lkr))} per {unit}",
                "amount_lkr": money(amount),
            }
        )
    total = page_total + sum((Decimal(e["amount_lkr"]) for e in extras), Decimal("0"))
    return {
        "material_id": material.id,
        "material": material.name,
        "colour_mode": colour_mode,
        "colour_name": COLOUR_NAMES[colour_mode],
        "sides": sides,
        "binding": binding,
        "price_per_page_lkr": money(per_page),
        "pages": pages,
        "copies": copies,
        "page_total_lkr": money(page_total),
        "extras": extras,
        "total_lkr": money(total),
        "note": ESTIMATE_NOTE,
    }


def seed_samples(db: Session) -> int:
    """Load the test materials and prices when the tables are empty. Returns the number added."""
    added = 0
    if db.scalar(select(Material.id).limit(1)) is None:
        for name, gsm, sizes, colour, bw in SAMPLE_MATERIALS:
            material = Material(name=name, gsm=gsm, sizes=sizes, is_active=True)
            db.add(material)
            db.flush()
            db.add(Price(material_id=material.id, colour_mode="colour", price_per_page_lkr=Decimal(colour)))
            db.add(Price(material_id=material.id, colour_mode="bw", price_per_page_lkr=Decimal(bw)))
            added += 1
    for code, name, unit, amount in SAMPLE_EXTRAS:
        if db.get(Extra, code) is None:
            db.add(Extra(code=code, name=name, unit=unit, price_lkr=Decimal(amount)))
    return added
