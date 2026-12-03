"""Test setup. The tests use SQLite and a scripted fake LLM and a temp upload folder.

So they cost nothing and need no network. QA checks the real Gemini model with
the 30-chat test set (docs/how_to_run_and_test.md).
"""

import io
import json
import os
import tempfile
import zipfile
from collections.abc import Callable

TMP = tempfile.mkdtemp(prefix="printing_test_")
os.environ.update(
    DATABASE_URL=f"sqlite:///{os.path.join(TMP, 'test.db')}",
    UPLOAD_DIR=os.path.join(TMP, "uploads"),
    JWT_SECRET="test-secret-that-is-long-enough-for-hs256",
    COOKIE_SECURE="false",
    DAILY_COST_LIMIT_USD="0",
    DOCX_CONVERTER="metadata",
    N8N_WEBHOOK_URL="",
    GOOGLE_API_KEY="test",
    APP_URL="https://print.example.lk",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from langchain_core.language_models import BaseChatModel  # noqa: E402
from langchain_core.messages import AIMessage, BaseMessage  # noqa: E402
from langchain_core.outputs import ChatGeneration, ChatResult  # noqa: E402
from pypdf import PdfWriter  # noqa: E402

from printing_api import agent  # noqa: E402
from printing_api.db import Base, SessionLocal, engine  # noqa: E402
from printing_api.main import app  # noqa: E402
from printing_api.models import Staff  # noqa: E402
from printing_api.pricing import seed_samples  # noqa: E402
from printing_api.security import hash_password, limiter  # noqa: E402

PASSWORD = "correct-horse-battery"


# ---------- Fake LLM ----------
Step = AIMessage | Callable[[list[BaseMessage]], AIMessage]


class ScriptModel(BaseChatModel):
    """Returns the next message of the script on each call. bind_tools returns itself."""

    script: list = []
    calls: list = []
    error: bool = False

    @property
    def _llm_type(self) -> str:
        return "script-model"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        self.calls.append(messages)
        if self.error:
            raise RuntimeError("API key not valid")
        step = self.script.pop(0) if self.script else AIMessage("OK.")
        message = step(messages) if callable(step) else step
        return ChatResult(generations=[ChatGeneration(message=message)])


def call(name: str, **args) -> AIMessage:
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"call_{name}"}])


def say(text: str) -> AIMessage:
    return AIMessage(content=text)


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db, db.begin():
        seed_samples(db)
    limiter.reset()
    yield


@pytest.fixture
def model() -> ScriptModel:
    fake = ScriptModel(script=[], calls=[])
    agent.set_model(fake)
    yield fake
    agent.set_model(None)


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as c:
        yield c


class Customer:
    """A widget session."""

    def __init__(self, client: TestClient) -> None:
        self.client = client
        res = client.post("/api/chats")
        assert res.status_code == 201, res.text
        self.start = res.json()
        self.headers = {"X-Chat-Token": self.start["token"]}

    def send(self, text: str = "", after_upload: bool = False) -> tuple[str, list[dict]]:
        res = self.client.post("/api/chat/messages", json={"text": text, "after_upload": after_upload}, headers=self.headers)
        assert res.status_code == 200, res.text
        return read_stream(res)

    def upload(self, name: str, data: bytes):
        return self.client.post("/api/chat/files", files={"file": (name, data, "application/octet-stream")}, headers=self.headers)

    def state(self) -> dict:
        return self.client.get("/api/chat", headers=self.headers).json()


@pytest.fixture
def customer(client, model) -> Customer:
    return Customer(client)


def read_stream(res) -> tuple[str, list[dict]]:
    events = [json.loads(line[6:]) for line in res.text.splitlines() if line.startswith("data: ")]
    text = "".join(e["text"] for e in events if e["type"] == "text")
    return text, events


def cards(events: list[dict], kind: str) -> list[dict]:
    return [e["card"] for e in events if e["type"] == "card" and e["card"]["type"] == kind]


# ---------- Test files ----------
def pdf_bytes(pages: int) -> bytes:
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=595, height=842)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


JPG = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00" + b"\x00" * 200
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 200
EXE = b"MZ\x90\x00\x03\x00\x00\x00" + b"\x00" * 200


def docx_bytes(pages: int | None = 3, macros: bool = False) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as zf:
        ctype = "application/vnd.ms-word.document.macroEnabled.main+xml" if macros else "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
        zf.writestr("[Content_Types].xml", f'<Types><Override ContentType="{ctype}"/></Types>')
        zf.writestr("word/document.xml", "<w:document/>")
        if pages is not None:
            zf.writestr("docProps/app.xml", f"<Properties><Pages>{pages}</Pages></Properties>")
        if macros:
            zf.writestr("word/vbaProject.bin", b"\x00")
    return out.getvalue()


# ---------- Staff ----------
def make_staff(email: str, role: str = "staff", active: bool = True) -> None:
    with SessionLocal() as db, db.begin():
        db.add(Staff(email=email, full_name=email.split("@")[0], role=role, is_active=active, password_hash=hash_password(PASSWORD)))


def login(client: TestClient, email: str, role: str = "staff") -> TestClient:
    make_staff(email, role)
    res = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    assert res.status_code == 200, res.text
    return client


# ---------- Order helpers ----------
FULL_DETAILS = dict(
    material_id=1,
    paper_size="A4",
    colour_mode="bw",
    sides="single",
    copies=3,
    customer_name="Test Customer",
    phone="0771234567",
    email="customer@example.lk",
    delivery_type="pickup",
)


def place_order(customer: Customer, model: ScriptModel, pages: int = 10) -> dict:
    """Upload a PDF and fill every detail and confirm. Return the confirm response."""
    assert customer.upload("job.pdf", pdf_bytes(pages)).status_code == 201
    model.script += [call("save_order_details", mode="order", **FULL_DETAILS), call("show_order_summary"), say("Please check the card.")]
    _, events = customer.send("Here are all my details.")
    summary = cards(events, "summary")[0]["summary"]
    res = customer.client.post("/api/chat/confirm", json={"summary_id": summary["id"]}, headers=customer.headers)
    assert res.status_code == 201, res.text
    return res.json()
