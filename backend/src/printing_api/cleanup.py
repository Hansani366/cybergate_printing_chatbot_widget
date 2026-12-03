"""Delete uploaded files on time (ISD-008).

- A file of an order is deleted FILE_KEEP_DAYS days after the order is
  Completed or Cancelled.
- A file that never became part of an order is deleted FILE_KEEP_DAYS days
  after the upload. It is a price check or a chat the customer left.

The files row stays with deleted_at set. So staff can see that a file existed.
"""

import asyncio
import logging
from datetime import timedelta

from sqlalchemy import exists, select

from . import config, files
from .db import SessionLocal, in_thread
from .models import File, Order, OrderFile, utcnow

log = logging.getLogger("printing_api.cleanup")


def delete_old_files() -> int:
    limit = utcnow() - timedelta(days=config.FILE_KEEP_DAYS)
    in_order = exists().where(OrderFile.file_id == File.id)
    closed_order = (
        exists()
        .where(OrderFile.file_id == File.id, OrderFile.order_id == Order.id)
        .where(Order.closed_at.is_not(None), Order.closed_at < limit)
    )
    with SessionLocal() as db, db.begin():
        rows = db.scalars(
            select(File).where(File.deleted_at.is_(None)).where(closed_order | (~in_order & (File.uploaded_at < limit)))
        ).all()
        for row in rows:
            files.remove(row.storage_path)
            row.deleted_at = utcnow()
        return len(rows)


async def run_forever() -> None:
    while True:
        try:
            count = await in_thread(delete_old_files)
            if count:
                log.info("Deleted %s old uploaded files", count)
        except Exception as exc:
            log.error("File cleanup error: %s", exc.__class__.__name__)
        await asyncio.sleep(config.CLEANUP_INTERVAL_S)
