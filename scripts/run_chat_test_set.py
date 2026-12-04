"""Run the chat test set against a running API with the real Gemini model (TC-032 and NFR-009).

Each line of the JSONL file is one test chat:

    {"id": "T01", "upload_pages": 10, "turns": ["...", "..."], "expect": {"copies": 3, "colour_mode": "bw"}}

- upload_pages (optional): upload a blank PDF with this many pages first.
- turns: the customer messages in order.
- expect: the order state fields that must be saved at the end. "summary_shown": true checks
  that the summary card was shown.

It also times the first words of each reply (TC-033: 95% within 3 seconds).

    cd backend
    uv run python ../scripts/run_chat_test_set.py ../samples/chat_test_set_sample.jsonl --base http://localhost:8050

Pass: at least 28 of 30 chats (NFR-009). Save the output with the test report.
"""

import argparse
import io
import json
import sys
import time

import httpx
from pypdf import PdfWriter


def pdf(pages: int) -> bytes:
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=595, height=842)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def send(client: httpx.Client, headers: dict, text: str, after_upload: bool = False) -> tuple[str, float | None]:
    start = time.perf_counter()
    first = None
    reply = ""
    with client.stream("POST", "/api/chat/messages", json={"text": text, "after_upload": after_upload}, headers=headers, timeout=60) as res:
        res.raise_for_status()
        for line in res.iter_lines():
            if not line.startswith("data: "):
                continue
            event = json.loads(line[6:])
            if event["type"] in ("text", "card") and first is None:
                first = time.perf_counter() - start
            if event["type"] == "text":
                reply += event["text"]
            if event["type"] == "error":
                reply += f"[error {event['error']}]"
    return reply, first


def run_case(client: httpx.Client, case: dict, verbose: bool) -> tuple[bool, list[float], list[str]]:
    start = client.post("/api/chats").json()
    headers = {"X-Chat-Token": start["token"]}
    times: list[float] = []
    if case.get("upload_pages"):
        res = client.post("/api/chat/files", files={"file": ("test.pdf", pdf(case["upload_pages"]), "application/pdf")}, headers=headers)
        res.raise_for_status()
        reply, first = send(client, headers, "", after_upload=True)
        times += [first] if first else []
        if verbose:
            print(f"    agent: {reply}")
    for turn in case["turns"]:
        reply, first = send(client, headers, turn)
        times += [first] if first else []
        if verbose:
            print(f"    customer: {turn}\n    agent: {reply}")
    state = client.get("/api/chat", headers=headers).json()["state"]
    problems = []
    for key, want in case["expect"].items():
        got = state.get(key)
        if key == "material":
            got = (got or {}).get("name")
        if got != want:
            problems.append(f"{key}: want {want!r} got {got!r}")
    return not problems, times, problems


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--base", default="http://localhost:8000")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as f:
        cases = [json.loads(line) for line in f if line.strip()]
    passed = 0
    all_times: list[float] = []
    with httpx.Client(base_url=args.base) as client:
        for case in cases:
            ok, times, problems = run_case(client, case, args.verbose)
            all_times += times
            passed += ok
            print(f"{case['id']}: {'PASS' if ok else 'FAIL'} {'; '.join(problems)}")
    fast = sum(1 for t in all_times if t <= 3.0)
    print(f"\nChats: {passed} of {len(cases)} passed (NFR-009 needs 28 of 30).")
    if all_times:
        print(f"First words within 3 seconds: {fast} of {len(all_times)} replies ({100 * fast / len(all_times):.0f}%). NFR-005 needs 95%.")
    sys.exit(0 if passed >= len(cases) - 2 else 1)


if __name__ == "__main__":
    main()
