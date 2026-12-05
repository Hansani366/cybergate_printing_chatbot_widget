# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The Cybergate Printing Order Chatbot: a website chat widget and a full order page with a chat AI agent. Customers check a price or place a printing order or check an order status. An n8n workflow records leads and orders in a Google Sheet and sends the emails. It is a first release and not a POC (weeks 16-18 of the internship). It implements `docs/requirements.md` (the SRS with the IDs `FR-*` and `NFR-*` and `TC-*`). `docs/industry_scope.md` (the ISD with the IDs `ISD-*`) comes first: **read it before you plan or change anything.** If a request breaks a MUST NOT rule then stop and tell the developer. Build only the ISD "Build" group. Ask before you add anything from the "Skip" group (CRM, Sinhala and Tamil replies, delivery tracking). Never add card payments (ISD-022). List the ISD rules each change touches in the commit message. `docs/README.md` lists every document and the known differences between the SRS and the code.

One repo has three parts. `backend/` is FastAPI + SQLAlchemy + LangGraph + Gemini on Python 3.12 with uv. `web/` is React 19 + Vite + React Router + Tailwind 4. It is a single page app with no server code. `n8n/` holds the workflow exports. One `.env` at the repo root (copy `sample.env`).

## Commands

```bash
# backend/
uv sync
uv run pytest -q                                    # 58 tests on SQLite with a scripted fake LLM
uv run pytest -q tests/test_chat.py::test_place_order
uv run python -m printing_api                       # API on :8000 (needs DATABASE_URL, JWT_SECRET, UPLOAD_DIR)
uv run python -m printing_api create-admin EMAIL
uv run python -m printing_api send-outbox           # send waiting n8n events now
uv run python -m printing_api cleanup-files         # delete old uploads now
uv run python ../scripts/run_chat_test_set.py ../samples/chat_test_set_sample.jsonl --base URL   # real Gemini

# web/
npm install
npm run dev                                         # :3000, rewrites /api to API_URL (default localhost:8000)
npm run lint
npm run build                                       # the type check for web/

# all of it
docker compose up -d --build                        # http://localhost:8050
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d db   # only the database on :5432
```

`docs/how_to_run_and_test.md` has the full local run and maps every SRS test case to a test or a manual step. Keep it in sync with the commands here.

## Architecture

### The main rule: the code owns the order, the LLM owns the words

- The LLM never works out a price (ISD-020). `pricing.estimate()` does. The chat tools and the calculator and the form all call it.
- The LLM never creates an order (ISD-021). Only `POST /api/chat/confirm` does, with the id of the summary card the customer saw. Any saved change removes `draft["summary"]`, so an old card gets a 409.
- The order details live in `chats.draft`. `orders.apply_changes()` checks every field. The tools return the errors and the missing fields to the LLM.

### Backend (`backend/src/printing_api/`)

- **`config.py`**: every setting with its default, read once at import. Other modules use `config.NAME` so tests can monkeypatch. A new setting must also go in `sample.env`.
- **`agent.py`**: LangGraph `agent -> tools -> agent` with `ToolNode`. No checkpointer: the `messages` table is the chat store. The graph gets the last `HISTORY_LIMIT` messages as plain text. The system prompt is built again on every step with `orders.describe()` as JSON in `<order_state>`. So the model always sees the saved details. `set_model()` swaps in a fake for tests. Gemini (`gemini-3.5-flash-lite`) runs with `thinking_level="minimal"` for speed and cost. Gemini 3 models refuse `thinking_budget=0`.
- **`tools.py`**: the tools read `chat_id` and an `events` list from the run config. Tools that show something append a card (`choices`, `price`, `summary`, `status`). The route sends the cards after the text.
- **`prompts.py`**: the system prompt and the fixed texts (greeting, privacy note, order done). Run the chat test set after any prompt change.
- **`orders.py`**: the draft and the field checks and the page count of the order and the summary. Also the leads (one per chat) and `create_order()` and the n8n payloads (`sheet_row()` uses the sheet column names). `enqueue()` adds an outbox row in the same transaction as the change.
- **`outbox.py`**: one worker sends outbox rows in id order to `N8N_WEBHOOK_URL`. Each row gets 3 tries. It stops at the first row n8n does not take and tries again after `OUTBOX_INTERVAL_S`. `kick()` wakes it after a commit and is safe from any thread. A 4xx marks the row `failed` for a person.
- **`files.py`**: the type comes from the first bytes, and the name must match it. A DOCX with macros is refused. PDF pages come from pypdf. DOCX goes through LibreOffice (`soffice --convert-to pdf` with its own temp profile) or falls back to Word's saved page count. Files are stored under random names. Downloads need a staff login or an HMAC signed link (`JWT_SECRET`) that lasts `FILE_LINK_DAYS`.
- **`cleanup.py`**: deletes files 30 days after the order is Completed or Cancelled. Also files never used in an order 30 days after the upload.
- **`routes/chat.py`**: the customer has no login. `POST /api/chats` returns a random token. The widget sends it as `X-Chat-Token` and only its sha256 is stored. `POST /api/chat/messages` streams SSE events `text` then `card` then `done` (or `error: llm_failed`, which makes the widget offer the order form). `after_upload: true` answers the upload message without saving a new customer message. The rate limit lives in memory. So run **one API worker**.
- **`main.py`**: starts the outbox worker and the cleanup loop. The access log prints only the method and the path and the status. **Never log message text, phone numbers or email addresses** (NFR-019). A test checks this.
- Times: SQLite gives back naive UTC times. Use `models.aware()` before `.astimezone()`.
- Tables come from `Base.metadata.create_all` at start and the sample prices load when the tables are empty. **There is no Alembic yet**: add it before the first change to an existing table.

### Web (`web/src/`)

- `components/ChatPanel.tsx` is the chat of both `/` (full order page) and `/embed` (inside the widget iframe). It keeps the token in localStorage (`lib/chat.ts`), so closing the widget keeps the chat.
- `public/widget.js` is plain JavaScript with no build step. It adds the round button and loads `/embed` in an iframe. Both live in the shadow root of one host element (`#cybergate-printing-chat`, `:host{all:initial}`), so website CSS cannot restyle them; keep all widget CSS inside that shadow root, never in `document.head`. `widget-test.html` has hostile `button`/`svg`/`iframe`/`div` rules on purpose to show this. Keep it small (NFR-006: under 100 KB). `/embed` may be framed only by `WIDGET_ALLOWED_ORIGINS` (`web/nginx.conf.template`, filled in when the web container starts). Every other page sends `X-Frame-Options: DENY`.
- `components/Cards.tsx` draws the cards. Only the newest agent message has working buttons.
- `components/FallbackForm.tsx` posts to `/api/chat/form-order`: first without `confirm` for the estimate, then with `confirm: true`.
- `App.tsx` holds the routes. Admin pages are in `pages/admin/` and share `AdminShell` through a layout route. `lib/admin.ts` sends a 401 to `/admin/login`.
- Every screen must work at 360px with no side scroll (NFR-001). Colours are CSS variables in `src/globals.css` and are placeholders until the Cybergate brand colours arrive. The logo files are in `public/` (`cybergate-logo.png` full, `cybergate-mark.png` the round G, also the favicon). The `Logo` component in `components/ui.tsx` shows them.
- The project requirement is React (not Next.js). Do not add server rendering or a Node server. Check the web app with `npm run lint` and `npm run build` (`tsc` then `vite build`).

### n8n (`n8n/`)

The workflow JSON is generated, so keep it valid JSON. `n8n/README.md` explains the import and the sheet columns. If you change `orders.sheet_row()` keys, change the sheet headers too.

## Code checks

- Pre-commit hooks run on every commit: file hygiene, gitleaks (secrets) and `ruff check` (`ruff.toml`) and ESLint for `web/`. Run them all with `uvx pre-commit run --all-files`. Do not skip them with `--no-verify`.
- Dependabot: `.github/dependabot.yml` for GitHub and `.gitlab/dependabot.yml` with `.gitlab/dependabot-ci.yml` for GitLab (dependabot-gitlab, weekly pipeline schedule with `DEPENDABOT=true`). Keep both config files in step.

## Deployment

Manual deployment (no CI/CD yet): clone the release tag on the VPS and run `docker compose up -d --build`. Four containers: `db` (postgres:16-alpine) and `api` and `web` (built from this repo) and `nginx`. The `api` image has LibreOffice Writer. Uploads live in the `uploads` volume. Only `nginx` has a host port, on `127.0.0.1:${HTTP_PORT}`. The host Nginx with Certbot adds HTTPS and must use `proxy_buffering off`. `docs/deployment_guide.md` is the step-by-step guide. Keep it in sync when ports, settings or steps change.

## Writing rules

Docs, UI text, prompts and emails use simple B2 English with short sentences. No em dashes. At most one comma per sentence.

## Git

This folder is its own repo (branch `main`). It will later go to GitHub as its own repository. Never commit or push without the user's permission. Ask each time. Commit straight to `main`. Never commit `.env`, uploaded files, real price lists or database dumps.
