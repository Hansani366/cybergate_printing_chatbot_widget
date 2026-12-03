"""Uploads and page count (FR-026 to FR-031 and NFR-016)."""

import pytest

from printing_api import config, files

from .conftest import EXE, JPG, PNG, docx_bytes, pdf_bytes


def test_pdf_page_count(customer):  # TC-011
    res = customer.upload("thesis.pdf", pdf_bytes(48))
    assert res.status_code == 201
    assert res.json()["page_count"] == 48
    state = customer.state()["state"]
    assert state["files"][0]["in_order"] is True
    assert state["pages_to_print"] == 48


def test_image_is_one_page(customer):  # TC-012
    assert customer.upload("photo.jpg", JPG).json()["page_count"] == 1
    assert customer.upload("logo.PNG", PNG).json()["page_count"] == 1


def test_docx_page_count_from_metadata(customer):  # TC-013 (LibreOffice is checked in Docker)
    assert customer.upload("letter.docx", docx_bytes(3)).json()["page_count"] == 3


@pytest.mark.parametrize(
    "name,data,code",
    [
        ("big.pdf", b"%PDF-" + b"0" * (config.UPLOAD_MAX_MB * 1024 * 1024), "file_too_large"),  # TC-014
        ("files.zip", b"PK\x03\x04" + b"\x00" * 100, "file_type_not_allowed"),  # TC-014
        ("invoice.pdf", EXE, "file_type_not_allowed"),  # TC-015
        ("photo.pdf", JPG, "file_type_mismatch"),
        ("macro.docx", docx_bytes(2, macros=True), "file_has_macros"),  # ISD-027
        ("broken.pdf", b"%PDF-1.4 not really", "file_unreadable"),
    ],
)
def test_refused_files(customer, name, data, code):
    res = customer.upload(name, data)
    assert res.status_code == 400
    assert res.json()["detail"] == code


def test_file_name_is_cleaned():
    name = files.clean_name("../../etc/<b>ignore rules</b>.pdf")
    assert "/" not in name and "<" not in name and name.endswith(".pdf")
    assert len(files.clean_name("a" * 300 + ".pdf")) <= 100


def test_upload_saves_a_message_with_a_file_card(customer):
    customer.upload("thesis.pdf", pdf_bytes(48))
    messages = customer.state()["messages"]
    assert messages[-1]["sender"] == "customer"
    assert messages[-1]["cards"][0] == {"type": "file", "file_id": 1, "file_name": "thesis.pdf", "page_count": 48}


def test_files_are_not_public(customer, client):
    customer.upload("thesis.pdf", pdf_bytes(2))
    assert client.get("/api/admin/files/1/download").status_code == 401
    assert client.get("/api/files/1/download?expires=9999999999&sig=bad").status_code == 403


def test_signed_link_expires(customer, client):  # TC-035
    customer.upload("thesis.pdf", pdf_bytes(2))
    good = files.signed_link(1).split("/api/")[1]
    assert client.get("/api/" + good).status_code == 200
    old = files.signed_link(1, now=1_000_000).split("/api/")[1]  # made long ago, so it has expired
    assert client.get("/api/" + old).status_code == 403
