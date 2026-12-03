"""Admin pages (FR-050 to FR-059)."""

from sqlalchemy import select

from printing_api.db import SessionLocal
from printing_api.models import Outbox

from .conftest import PASSWORD, call, login, make_staff, place_order, say


def test_login_and_roles(client):  # TC-028 and TC-029
    login(client, "staff@example.lk")
    assert client.get("/api/admin/orders").status_code == 200
    assert client.get("/api/admin/materials").status_code == 403
    assert client.put("/api/admin/prices", json={"material_id": 1, "colour_mode": "colour", "price_per_page_lkr": "1"}).status_code == 403
    assert client.get("/api/admin/staff").status_code == 403


def test_wrong_password_and_disabled_account(client):
    make_staff("off@example.lk", active=False)
    assert client.post("/api/auth/login", json={"email": "off@example.lk", "password": PASSWORD}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "off@example.lk", "password": "wrong-password"}).status_code == 401


def test_staff_sees_order_and_downloads_file(client, customer, model):  # TC-028 and FR-058
    place_order(customer, model)
    login(client, "staff@example.lk")
    rows = client.get("/api/admin/orders").json()
    assert rows[0]["order_no"].endswith("-0001")
    detail = client.get(f"/api/admin/orders/{rows[0]['id']}").json()
    assert detail["files"][0]["page_count"] == 10
    assert any(m["sender"] == "customer" for m in detail["chat"])
    res = client.get(f"/api/admin/files/{detail['files'][0]['id']}/download")
    assert res.status_code == 200 and res.content.startswith(b"%PDF-")


def test_filters(client, customer, model):  # FR-057
    place_order(customer, model)
    login(client, "staff@example.lk")
    assert len(client.get("/api/admin/orders?status=Ready").json()) == 0
    assert len(client.get("/api/admin/orders?status=Received").json()) == 1
    assert len(client.get("/api/admin/orders?date_from=2000-01-01").json()) == 1
    assert len(client.get("/api/admin/orders?date_to=2000-01-01").json()) == 0


def test_status_change_queues_an_event(client, customer, model):  # TC-027 and FR-049
    place_order(customer, model)
    login(client, "staff@example.lk")
    assert client.patch("/api/admin/orders/1", json={"status": "Ready"}).json()["status"] == "Ready"
    assert client.patch("/api/admin/orders/1", json={"status": "Lost"}).status_code == 422
    with SessionLocal() as db:
        event = db.scalars(select(Outbox).order_by(Outbox.id.desc())).first()
    assert event.event == "order.status_changed"
    assert event.payload["status"] == "Ready" and event.payload["sheet_row"]["Order status"] == "Ready"


def test_admin_changes_price_and_turns_off_material(client, customer, model):  # TC-019 and TC-030
    login(client, "admin@example.lk", "admin")
    assert client.put("/api/admin/prices", json={"material_id": 1, "colour_mode": "colour", "price_per_page_lkr": "40.00"}).status_code == 200
    assert client.post("/api/price", json={"material_id": 1, "colour_mode": "colour", "pages": 1, "copies": 1}).json()["total_lkr"] == "40.00"
    assert client.patch("/api/admin/materials/2", json={"is_active": False}).status_code == 200
    assert 2 not in [m["id"] for m in client.get("/api/options").json()["materials"]]
    model.script += [call("save_order_details", material_id=2), say("That paper is not available.")]
    customer.send("100 gsm please")
    assert "not available" in model.calls[-1][-1].content


def test_admin_adds_material_and_staff(client):
    login(client, "admin@example.lk", "admin")
    res = client.post(
        "/api/admin/materials",
        json={"name": "Photo paper", "gsm": 200, "sizes": ["a4"], "price_colour_lkr": "100", "price_bw_lkr": "80"},
    )
    assert res.status_code == 201
    rows = client.get("/api/admin/materials").json()["materials"]
    assert rows[-1]["sizes"] == ["A4"] and rows[-1]["price_colour_lkr"] == "100.00"
    res = client.post("/api/admin/staff", json={"email": "new@example.lk", "full_name": "New Staff", "role": "staff", "password": "a-long-password"})
    assert res.status_code == 201
    staff_id = res.json()["id"]
    assert client.patch(f"/api/admin/staff/{staff_id}", json={"is_active": False}).json()["is_active"] is False
    me = client.get("/api/auth/me").json()
    assert client.patch(f"/api/admin/staff/{me['id']}", json={"is_active": False}).status_code == 409


def test_disabled_staff_is_logged_out_at_once(client):
    login(client, "staff@example.lk")
    with SessionLocal() as db, db.begin():
        from printing_api.models import Staff

        db.scalar(select(Staff).where(Staff.email == "staff@example.lk")).is_active = False
    assert client.get("/api/admin/orders").status_code == 401


def test_usage_report(client):  # FR-059
    login(client, "admin@example.lk", "admin")
    body = client.get("/api/admin/usage?days=7").json()
    assert len(body["days"]) == 7
