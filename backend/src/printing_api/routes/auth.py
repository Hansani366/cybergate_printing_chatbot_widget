"""Staff login (FR-050)."""

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import config
from ..db import get_db
from ..models import Staff
from ..security import (
    check_password,
    clear_session_cookie,
    client_ip,
    current_staff,
    limiter,
    set_session_cookie,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


def staff_out(staff: Staff) -> dict:
    return {"id": staff.id, "email": staff.email, "full_name": staff.full_name, "role": staff.role, "is_active": staff.is_active}


@router.post("/login")
def login(body: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    if not limiter.allow(f"login:{client_ip(request)}", config.LOGIN_TRIES_PER_MINUTE):
        raise HTTPException(429, "too_many_requests")
    staff = db.scalar(select(Staff).where(Staff.email == body.email.lower()))
    if staff is None or not check_password(body.password, staff.password_hash):
        raise HTTPException(401, "wrong_login")
    if not staff.is_active:
        raise HTTPException(401, "account_disabled")
    set_session_cookie(response, staff)
    return staff_out(staff)


@router.post("/logout")
def logout(response: Response):
    clear_session_cookie(response)
    return {"ok": True}


@router.get("/me")
def me(staff: Staff = Depends(current_staff)):
    return staff_out(staff)
