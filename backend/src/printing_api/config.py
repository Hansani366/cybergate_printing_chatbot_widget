"""Every setting of the API. Each one is read once here with its default.

A new setting must also go in sample.env at the repo root. Other modules use
`config.NAME` (not `from config import NAME`) so tests can change a value.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Local runs start in backend/. So read backend/.env and then the root .env.
load_dotenv(Path.cwd() / ".env")
load_dotenv(Path.cwd().parent / ".env")


def env(name: str, default: str = "") -> str:
    value = os.getenv(name, default)
    return value.strip().strip('"').strip("'")


def env_int(name: str, default: int) -> int:
    return int(env(name, str(default)))


def env_float(name: str, default: float) -> float:
    return float(env(name, str(default)))


def env_bool(name: str, default: bool) -> bool:
    return env(name, "true" if default else "false").lower() in ("1", "true", "yes")


# ---------- App ----------
APP_URL = env("APP_URL", "http://localhost:3000")  # public URL. Used in signed file links.
TIMEZONE = env("TIMEZONE", "Asia/Colombo")  # the day of the cost record and of order dates
LOG_LEVEL = env("LOG_LEVEL", "INFO")

# ---------- Database ----------
DATABASE_URL = env("DATABASE_URL", "postgresql+psycopg://printing:change-me@localhost:5432/printing")

# ---------- Staff login (FR-050) ----------
JWT_SECRET = env("JWT_SECRET")
SESSION_IDLE_MINUTES = env_int("SESSION_IDLE_MINUTES", 60)
COOKIE_SECURE = env_bool("COOKIE_SECURE", True)  # false only for local http runs
LOGIN_TRIES_PER_MINUTE = env_int("LOGIN_TRIES_PER_MINUTE", 10)

# ---------- LLM (Gemini) ----------
GOOGLE_API_KEY = env("GOOGLE_API_KEY")
LLM_MODEL = env("LLM_MODEL", "gemini-3.5-flash-lite")
# USD for 1 million tokens. Check the Gemini pricing page before a release.
LLM_PRICE_IN = env_float("LLM_PRICE_IN", 0.30)
LLM_PRICE_OUT = env_float("LLM_PRICE_OUT", 2.50)
LLM_TIMEOUT_S = env_float("LLM_TIMEOUT_S", 30)
MAX_OUTPUT_TOKENS = env_int("MAX_OUTPUT_TOKENS", 400)  # replies are at most three short sentences (NFR-003)
HISTORY_LIMIT = env_int("HISTORY_LIMIT", 8)  # chat messages sent to the LLM. The order state goes separately.
MAX_MESSAGE_CHARS = env_int("MAX_MESSAGE_CHARS", 1000)

# ---------- Limits (NFR-017 and ISD-012 and ISD-015) ----------
MESSAGES_PER_MINUTE = env_int("MESSAGES_PER_MINUTE", 30)  # per chat session
NEW_CHATS_PER_MINUTE = env_int("NEW_CHATS_PER_MINUTE", 20)  # per IP address
STATUS_CHECKS_PER_MINUTE = env_int("STATUS_CHECKS_PER_MINUTE", 10)  # per IP address
DAILY_COST_LIMIT_USD = env_float("DAILY_COST_LIMIT_USD", 3.0)  # 0 turns the app limit off
MAX_COPIES = env_int("MAX_COPIES", 1000)  # section 3.9.3
MAX_FILES_PER_CHAT = env_int("MAX_FILES_PER_CHAT", 10)

# ---------- Uploads (FR-026 to FR-032) ----------
UPLOAD_DIR = env("UPLOAD_DIR", "/data/uploads")
UPLOAD_MAX_MB = env_int("UPLOAD_MAX_MB", 25)  # FR-027
DOCX_CONVERTER = env("DOCX_CONVERTER", "libreoffice")  # libreoffice or metadata (FR-030)
SOFFICE_PATH = env("SOFFICE_PATH", "soffice")
CONVERT_TIMEOUT_S = env_int("CONVERT_TIMEOUT_S", 60)
FILE_LINK_DAYS = env_int("FILE_LINK_DAYS", 7)  # NFR-014
FILE_KEEP_DAYS = env_int("FILE_KEEP_DAYS", 30)  # ISD-008: days after the order is completed
CLEANUP_INTERVAL_S = env_int("CLEANUP_INTERVAL_S", 3600)

# ---------- n8n (FR-039 to FR-046 and FR-071) ----------
N8N_WEBHOOK_URL = env("N8N_WEBHOOK_URL")  # empty keeps events in the outbox
N8N_WEBHOOK_SECRET = env("N8N_WEBHOOK_SECRET")  # sent in the X-Webhook-Secret header
N8N_TIMEOUT_S = env_float("N8N_TIMEOUT_S", 10)
N8N_RETRIES = env_int("N8N_RETRIES", 3)  # FR-045
OUTBOX_INTERVAL_S = env_int("OUTBOX_INTERVAL_S", 60)  # NFR-011: resend after n8n comes back
PRINTING_TEAM_EMAIL = env("PRINTING_TEAM_EMAIL", "printing@example.lk")
