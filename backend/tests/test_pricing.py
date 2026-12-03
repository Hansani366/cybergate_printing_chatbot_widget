"""Price estimate (FR-033 to FR-037 and FR-066 and FR-069)."""

from decimal import Decimal

import pytest

from printing_api import pricing
from printing_api.db import SessionLocal
from printing_api.models import Price


def test_page_price_times_pages_and_copies():  # TC-017
    with SessionLocal() as db:
        result = pricing.estimate(db, 1, "colour", 10, 3)
    assert result["price_per_page_lkr"] == "25.00"
    assert result["total_lkr"] == "750.00"  # 30 x 25
    assert result["note"] == pricing.ESTIMATE_NOTE


def test_double_sided_and_spiral_are_added():  # TC-018
    with SessionLocal() as db:
        result = pricing.estimate(db, 1, "bw", 10, 2, "double", "spiral")
    # 20 printed pages x 5 + 20 x 1 double-sided + 2 copies x 150 spiral
    assert result["page_total_lkr"] == "100.00"
    assert [e["amount_lkr"] for e in result["extras"]] == ["20.00", "300.00"]
    assert result["total_lkr"] == "420.00"


def test_new_price_is_used_at_once():  # TC-019
    with SessionLocal() as db, db.begin():
        db.query(Price).filter_by(material_id=1, colour_mode="colour").one().price_per_page_lkr = Decimal("30.00")
    with SessionLocal() as db:
        assert pricing.estimate(db, 1, "colour", 1, 1)["total_lkr"] == "30.00"


@pytest.mark.parametrize(
    "args,code",
    [
        ((999, "colour", 1, 1), "material_not_available"),
        ((1, "purple", 1, 1), "invalid_colour_mode"),
        ((1, "colour", 0, 1), "invalid_quantity"),
    ],
)
def test_bad_input(args, code):
    with SessionLocal() as db, pytest.raises(pricing.PriceError) as err:
        pricing.estimate(db, *args)
    assert err.value.code == code


def test_calculator_works_without_the_llm(client):  # TC-043
    res = client.post("/api/price", json={"material_id": 1, "colour_mode": "colour", "pages": 10, "copies": 2})
    assert res.status_code == 200
    assert res.json()["total_lkr"] == "500.00"
    assert client.post("/api/price", json={"material_id": 1, "colour_mode": "colour", "pages": 1, "copies": 5000}).status_code == 422


def test_options_list_active_materials(client):
    body = client.get("/api/options").json()
    assert [m["name"] for m in body["materials"]][:2] == ["80 gsm bond paper", "100 gsm bond paper"]
    assert body["max_copies"] == 1000
