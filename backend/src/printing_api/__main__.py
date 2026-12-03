"""Command line.

    python -m printing_api                        start the API on port 8000
    python -m printing_api create-admin EMAIL     create the first admin (asks for the password)
    python -m printing_api cleanup-files          delete old uploaded files now (ISD-008)
    python -m printing_api send-outbox            send waiting n8n events now
"""

import argparse
import asyncio
import getpass
import os
import sys


def run_server() -> None:
    import uvicorn

    uvicorn.run(
        "printing_api.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        access_log=False,  # main.py logs requests without the query string
        proxy_headers=True,
        forwarded_allow_ips="*",
    )


def create_admin(email: str) -> None:
    from sqlalchemy import select

    from .db import SessionLocal, init_db
    from .models import Staff
    from .security import hash_password

    password = os.getenv("ADMIN_PASSWORD") or getpass.getpass("Password (10 to 72 characters): ")
    if not 10 <= len(password) <= 72:
        sys.exit("The password must have 10 to 72 characters.")
    init_db()
    with SessionLocal() as db, db.begin():
        if db.scalar(select(Staff).where(Staff.email == email.lower())):
            sys.exit(f"{email} already has an account.")
        db.add(Staff(email=email.lower(), full_name="Admin", role="admin", password_hash=hash_password(password)))
    print(f"Created the admin account {email}.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="printing_api")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("serve")
    admin = sub.add_parser("create-admin")
    admin.add_argument("email")
    sub.add_parser("cleanup-files")
    sub.add_parser("send-outbox")
    args = parser.parse_args()
    if args.command == "create-admin":
        create_admin(args.email)
    elif args.command == "cleanup-files":
        from .cleanup import delete_old_files
        from .db import init_db

        init_db()
        print(f"Deleted {delete_old_files()} files.")
    elif args.command == "send-outbox":
        from .db import init_db
        from .outbox import process_once

        init_db()
        print(f"Sent {asyncio.run(process_once())} events.")
    else:
        run_server()


if __name__ == "__main__":
    main()
