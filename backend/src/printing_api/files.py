"""Uploads: type and size checks, page count and signed download links.

- The real type comes from the first bytes of the file and not from its name
  (NFR-016 and ISD-006). The name must also end with the same type.
- A file is opened only to count its pages. No macro or script runs (ISD-027).
  A DOCX with macros is refused.
- Files are saved under a random name in UPLOAD_DIR. They are never public.
  Staff download them after login. The n8n email has a signed link that
  expires after FILE_LINK_DAYS days (NFR-014 and ISD-007).
"""

import hashlib
import hmac
import io
import re
import shutil
import subprocess
import tempfile
import time
import unicodedata
import uuid
import zipfile
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from . import config

EXTENSIONS = {"pdf": ("pdf",), "docx": ("docx",), "jpg": ("jpg", "jpeg"), "png": ("png",)}


class UploadError(Exception):
    """code is shown to the customer as a clear message (FR-027)."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def clean_name(name: str) -> str:
    """Keep a short and printable file name. It is still data and not an instruction (ISD-009)."""
    name = unicodedata.normalize("NFKC", Path(name or "file").name)
    name = "".join(ch for ch in name if ch.isprintable() and ch not in '<>"\\`')
    name = re.sub(r"\s+", " ", name).strip() or "file"
    if len(name) > 100:
        stem, dot, ext = name.rpartition(".")
        name = (stem[: 95 - len(ext)] + "..." + dot + ext) if dot else name[:100]
    return name


def detect_type(data: bytes) -> str | None:
    """Return pdf or docx or jpg or png from the first bytes. None for anything else."""
    if data.startswith(b"%PDF-"):
        return "pdf"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data.startswith(b"PK\x03\x04"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                names = set(zf.namelist())
                if "word/document.xml" not in names or "[Content_Types].xml" not in names:
                    return None
                types = zf.read("[Content_Types].xml").decode("utf-8", "ignore")
        except (zipfile.BadZipFile, KeyError, RuntimeError):
            return None
        if "macroEnabled" in types or any(n.lower().endswith("vbaproject.bin") for n in names):
            return "docm"  # refused (ISD-027)
        return "docx"
    return None


def check_upload(name: str, data: bytes) -> str:
    """Return the file type or raise UploadError."""
    if len(data) > config.UPLOAD_MAX_MB * 1024 * 1024:
        raise UploadError("file_too_large")
    if not data:
        raise UploadError("file_empty")
    kind = detect_type(data)
    if kind == "docm":
        raise UploadError("file_has_macros")
    if kind is None:
        raise UploadError("file_type_not_allowed")
    ext = Path(name).suffix.lower().lstrip(".")
    if ext not in EXTENSIONS[kind]:
        raise UploadError("file_type_mismatch")  # for example an EXE renamed to PDF fails above or here
    return kind


def pdf_pages(data: bytes) -> int:
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted and not reader.decrypt(""):
            raise UploadError("file_password_protected")
        count = len(reader.pages)
    except UploadError:
        raise
    except (PdfReadError, ValueError, KeyError, TypeError, OSError):
        raise UploadError("file_unreadable") from None
    if count < 1:
        raise UploadError("file_unreadable")
    return count


def _docx_metadata_pages(data: bytes) -> int:
    """Word saves the page count in docProps/app.xml. Other editors may not."""
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        try:
            app = zf.read("docProps/app.xml").decode("utf-8", "ignore")
        except KeyError:
            raise UploadError("docx_page_count_unknown") from None
    match = re.search(r"<Pages>(\d+)</Pages>", app)
    if not match or int(match.group(1)) < 1:
        raise UploadError("docx_page_count_unknown")
    return int(match.group(1))


def _docx_converted_pages(data: bytes) -> int:
    """Convert the DOCX to PDF with LibreOffice and count the PDF pages (FR-030).

    Each run gets its own LibreOffice profile in a temp folder. So two uploads
    at the same time do not block each other.
    """
    if shutil.which(config.SOFFICE_PATH) is None:
        raise FileNotFoundError(config.SOFFICE_PATH)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.docx"
        src.write_bytes(data)
        profile = Path(tmp) / "profile"
        subprocess.run(
            [
                config.SOFFICE_PATH,
                f"-env:UserInstallation=file://{profile}",
                "--headless",
                "--norestore",
                "--convert-to",
                "pdf",
                "--outdir",
                tmp,
                str(src),
            ],
            check=True,
            capture_output=True,
            timeout=config.CONVERT_TIMEOUT_S,
        )
        return pdf_pages((Path(tmp) / "in.pdf").read_bytes())


def docx_pages(data: bytes) -> int:
    if config.DOCX_CONVERTER == "libreoffice":
        try:
            return _docx_converted_pages(data)
        except (FileNotFoundError, subprocess.SubprocessError, OSError, UploadError):
            pass  # fall back to the saved page count
    return _docx_metadata_pages(data)


def count_pages(kind: str, data: bytes) -> int:
    """FR-028: a PDF counts its pages. An image is one page."""
    if kind == "pdf":
        return pdf_pages(data)
    if kind == "docx":
        return docx_pages(data)
    return 1


def store(kind: str, data: bytes) -> str:
    """Save the bytes under a random name. Return the name inside UPLOAD_DIR."""
    folder = Path(config.UPLOAD_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}.{kind}"
    (folder / name).write_bytes(data)
    return name


def path_of(storage_path: str) -> Path:
    folder = Path(config.UPLOAD_DIR).resolve()
    path = (folder / storage_path).resolve()
    if folder not in path.parents:
        raise UploadError("file_not_found")
    return path


def remove(storage_path: str) -> None:
    try:
        path_of(storage_path).unlink(missing_ok=True)
    except UploadError:
        pass


# ---------- Signed links (NFR-014) ----------
def _sign(file_id: int, expires: int) -> str:
    key = (config.JWT_SECRET or "").encode()
    return hmac.new(key, f"file:{file_id}:{expires}".encode(), hashlib.sha256).hexdigest()


def signed_link(file_id: int, now: float | None = None) -> str:
    expires = int((now or time.time()) + config.FILE_LINK_DAYS * 86400)
    return f"{config.APP_URL.rstrip('/')}/api/files/{file_id}/download?expires={expires}&sig={_sign(file_id, expires)}"


def link_is_valid(file_id: int, expires: int, sig: str) -> bool:
    if expires < time.time():
        return False
    return hmac.compare_digest(_sign(file_id, expires), sig)
