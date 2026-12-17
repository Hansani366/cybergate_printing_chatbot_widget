# How to Run on Windows

This guide runs the Cybergate printing order chatbot on a Windows 10 or Windows 11 computer. Run every command in **PowerShell** from the repo root unless a step says otherwise. For the tests and the test cases see [docs/how_to_run_and_test.md](docs/how_to_run_and_test.md).

The app has four parts:

- the React order page and chat widget
- the FastAPI API
- a PostgreSQL database
- Nginx

The chat uses the Gemini API. So you need a Gemini API key (`GOOGLE_API_KEY`) from Google AI Studio.

## 1. Install the tools

| Tool | Needed for | Install command |
| --- | --- | --- |
| Git | All ways | `winget install Git.Git` |
| Docker Desktop | Ways A and B | `winget install Docker.DockerDesktop` |
| Python 3.12 | Ways B and C | `winget install Python.Python.3.12` |
| uv | Ways B and C | `winget install astral-sh.uv` |
| Node.js 24 | Ways B and C | Download the Node.js 24 LTS installer from https://nodejs.org |

After the installs:

1. Close PowerShell and open it again, so it finds the new commands.
2. Open Docker Desktop once. If it asks to install or update WSL 2, accept and restart Windows. Wait until it shows **Engine running**.

Get the code:

```powershell
git clone <repository URL> cybergate_printing_order_chatbot
cd cybergate_printing_order_chatbot
```

## 2. Make the .env

```powershell
Copy-Item sample.env .env
notepad .env
```

Change these lines. Make each random value with `[guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')`.

```dotenv
POSTGRES_PASSWORD=<random value>
JWT_SECRET=<another random value>
GOOGLE_API_KEY=<your Gemini API key>

# Local run over http://
COOKIE_SECURE=false
WIDGET_ALLOWED_ORIGINS=http://localhost:8050 http://localhost:3000

# No n8n on your computer: events wait in the outbox table
N8N_WEBHOOK_URL=
```

Without `COOKIE_SECURE=false` the browser does not keep the staff login on `http://`.

## 3. Way A: run everything with Docker (recommended)

Also set `APP_URL=http://localhost:8050` in `.env`. Then:

```powershell
docker compose up -d --build
docker compose exec api python -m printing_api create-admin admin@example.lk
```

The second command asks for the admin password (10 to 72 characters). Then open:

| URL | What it is |
| --- | --- |
| http://localhost:8050/ | The order page with the price calculator and the status check |
| http://localhost:8050/widget-test.html | A test page that loads the chat widget with one script tag |
| http://localhost:8050/admin | The admin pages |
| http://localhost:8050/api/docs | The API documentation |

The API loads sample materials and prices at the first start. LibreOffice is inside the API image, so DOCX page counts work.

| Task | Command |
| --- | --- |
| Read the API logs | `docker compose logs -f api` |
| Stop the app (keep the data) | `docker compose down` |
| Stop and delete all data and uploads | `docker compose down -v` |

## 4. Way B: run the API and the web app on your computer

The database still runs in Docker. Add these lines to `.env` (use your `POSTGRES_PASSWORD`):

```dotenv
DATABASE_URL=postgresql+psycopg://printing:<POSTGRES_PASSWORD>@localhost:5432/printing
UPLOAD_DIR=./uploads
APP_URL=http://localhost:3000
DOCX_CONVERTER=metadata
```

`DOCX_CONVERTER=metadata` reads the page count that Word saved in the file. Use it when LibreOffice is not installed on your computer.

**Window 1: the database on localhost:5432**

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d db
```

**Window 2: the API on http://localhost:8000**

```powershell
cd backend
uv sync
uv run python -m printing_api create-admin admin@example.lk     # once
uv run python -m printing_api
```

**Window 3: the web app on http://localhost:3000**

```powershell
cd web
npm install
npm run dev
```

Open http://localhost:3000. The dev server sends `/api` to the API on port 8000.

## 5. Way C: a quick try without Docker

Use SQLite instead of PostgreSQL. Set `DATABASE_URL=sqlite:///./local.db` in `.env` and keep the other Way B lines. Then start only windows 2 and 3.

## 6. Run the checks

The tests use SQLite and need no API key.

```powershell
cd backend
uv run pytest -q
uv run ruff check
cd ..\web
npm run build
```

Events that wait in the outbox can be sent later with `uv run python -m printing_api send-outbox` (in `backend`), when `N8N_WEBHOOK_URL` is set.

## 7. Problems and fixes

| Problem | Fix |
| --- | --- |
| `npm : running scripts is disabled on this system` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. Then open PowerShell again. |
| `error during connect` or `docker daemon is not running` | Start Docker Desktop and wait for **Engine running**. |
| Staff log in but go back to the login page | Set `COOKIE_SECURE=false` in `.env` and restart the API. |
| The widget does not load on the test page | Add the page's address to `WIDGET_ALLOWED_ORIGINS` and run `docker compose up -d web`. |
| A DOCX upload fails without Docker | Set `DOCX_CONVERTER=metadata` in `.env`. |
| Port 5432 is already in use | Another PostgreSQL runs on your computer. Stop it in **Services** (`services.msc`), or change the port in `docker-compose.dev.yml` and in `DATABASE_URL`. |
