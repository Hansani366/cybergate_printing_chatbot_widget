"""Uploaded files are deleted on time (ISD-008)."""

from datetime import timedelta
from pathlib import Path

from printing_api import cleanup, config
from printing_api.db import SessionLocal
from printing_api.models import File, Order, utcnow

from .conftest import pdf_bytes, place_order


def test_old_files_are_deleted(customer, model):
    place_order(customer, model)  # file 1 belongs to the order
    customer.upload("left.pdf", pdf_bytes(1))  # file 2 never becomes part of an order
    with SessionLocal() as db:
        paths = [Path(config.UPLOAD_DIR) / f.storage_path for f in db.query(File).order_by(File.id)]
    assert cleanup.delete_old_files() == 0

    with SessionLocal() as db, db.begin():
        order = db.get(Order, 1)
        order.status, order.closed_at = "Completed", utcnow() - timedelta(days=31)
        db.get(File, 2).uploaded_at = utcnow() - timedelta(days=31)
    assert cleanup.delete_old_files() == 2
    assert not paths[0].exists() and not paths[1].exists()
    with SessionLocal() as db:
        assert all(f.deleted_at is not None for f in db.query(File))


def test_open_order_keeps_its_files(customer, model):
    place_order(customer, model)
    with SessionLocal() as db, db.begin():
        db.get(File, 1).uploaded_at = utcnow() - timedelta(days=90)
    assert cleanup.delete_old_files() == 0
