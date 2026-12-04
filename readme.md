# Cybergate Printing Order Chatbot

A chat AI agent that takes printing orders on the Cybergate website.
Customers open it from a round chat button on any page. The same chat also opens as a full order page.
It asks for every detail of the print job. It counts the pages of the uploaded file and shows a price estimate.
An n8n workflow records each price check and order in a Google Sheet. It emails the printing team and the customer.
Cybergate Services built it in weeks 16-18 of the internship (14-09-2026 to 04-10-2026).

- Requirements: [docs/requirements.md](docs/requirements.md) (the SRS)
- Industry rules: [docs/industry_scope.md](docs/industry_scope.md) (the ISD). When a rule and a feature request disagree the rule wins.
- How to run and test: [docs/how_to_run_and_test.md](docs/how_to_run_and_test.md)
- Deployment: [docs/deployment_guide.md](docs/deployment_guide.md)
- n8n workflows: [n8n/README.md](n8n/README.md)
- All documents and the differences from the SRS: [docs/README.md](docs/README.md)

## Where the data comes from

The chatbot does not scrape any website and has no knowledge base.

- **Materials and prices:** the admin enters them on the admin pages. They are stored in PostgreSQL. The first start loads sample values for testing (ISD "Fake" group).
- **Order details:** the customer gives them in the chat. The page count comes from the uploaded file.

## What each user can do

| Screen | Who | What it does |
| --- | --- | --- |
| Chat widget | Customer | Place an order step by step. Upload a file. Check a price. Check an order status. |
| Full order page | Customer | The same chat with a price calculator and a status check next to it |
| Order form | Customer | The same order fields when the chat is not available |
| Orders | Printing staff and admin | Orders with the newest first. Filters. File download. Status change. The chat of the order. |
| Materials and prices | Admin | Add and edit and turn off materials. Edit the price per page and the extras. |
| Staff | Admin | Create and disable staff accounts. Set a new password. |
| Usage | Admin | Orders and LLM cost per day |

## How it works

```text
Website ──<script src=".../widget.js">──> round button ──> iframe /embed
                                                                │
Browser ──HTTPS──> host Nginx ──> nginx container ──/api──> API (FastAPI + LangGraph) ──> PostgreSQL
                                         └──── / ────> web (React)            │   └──> Gemini API
                                                                              └──outbox──> n8n webhook
                                                                                   ├──> Gemini (AI check)
                                                                                   ├──> Google Sheets (leads)
                                                                                   └──> Gmail (team and customer)
```

1. The customer opens the widget and uploads a document. The API checks the real file type and counts the pages.
2. The agent asks for the missing details one at a time. It saves each detail with a tool. The code checks every value.
3. The agent calls a tool that works out the price from the price table. The LLM never writes a price itself.
4. The summary card shows every detail and the estimate. The customer presses "Confirm order". Only this button creates the order.
5. The API saves the order in PostgreSQL first. Then it sends the event to n8n. If n8n is down the event waits and is sent later.
6. n8n checks the order with Gemini. It updates the leads sheet and emails the printing team and the customer.

A price check works the same way without a file or contact details. It is recorded as an "Unconverted" lead. If the customer orders later the same row becomes "Converted".

## Folders

| Folder | What it is |
| --- | --- |
| `backend/` | FastAPI and SQLAlchemy and the LangGraph agent. Python 3.12 with uv. |
| `web/` | React 19 with Vite and React Router and Tailwind CSS 4. The widget script is `web/public/widget.js`. |
| `n8n/` | The n8n workflows and sample events |
| `nginx/` | The Nginx config inside Docker Compose. It turns off buffering for the reply stream. |
| `scripts/` | The daily backup and the chat test set runner |
| `samples/` | Sample test chats |
| `docs/` | The SRS and the ISD and the guides. `docs/references/` has copies of the Cybergate team guides. |

## Quick start

You need Docker. Copy `sample.env` to `.env` and fill in the values first.

```bash
docker compose up -d --build
docker compose exec api python -m printing_api create-admin admin@example.lk
```

Open http://localhost:8050 for the order page and http://localhost:8050/widget-test.html for the widget. The admin pages are at http://localhost:8050/admin.

## Code checks and dependency updates

- **Pre-commit hooks** run on every `git commit` ([.pre-commit-config.yaml](.pre-commit-config.yaml)). They check file hygiene and YAML/JSON/TOML files. gitleaks stops secrets such as API keys and passwords. Ruff checks the Python code ([ruff.toml](ruff.toml)). ESLint checks the web app (`npm install` in `web/` first).
  - Set them up once after you clone: `uvx pre-commit install`
  - Check every file: `uvx pre-commit run --all-files`
- **Dependabot** opens a pull request (GitHub) or a merge request (GitLab) when a dependency has an update or a security fix. Minor and patch updates come in one request a week.
  - GitHub: [.github/dependabot.yml](.github/dependabot.yml). GitHub runs it by itself.
  - GitLab: [.gitlab/dependabot.yml](.gitlab/dependabot.yml) and the jobs in [.gitlab/dependabot-ci.yml](.gitlab/dependabot-ci.yml). The comments at the top of the jobs file list the token and the weekly pipeline schedule to set up.
  - Keep the two files in step when you add a package folder or a Dockerfile.

## Rules that the code keeps

| Rule | Where |
| --- | --- |
| Prices come only from the price table. (FR-035 and ISD-020) | `backend/src/printing_api/pricing.py` and `tools.py` |
| No order without every detail and the "Confirm order" button. (FR-017 and FR-019 and ISD-021) | `orders.py` and `routes/chat.py` |
| The real file type is checked. Macros are refused. (NFR-016 and ISD-006 and ISD-027) | `files.py` |
| Files are private. Signed links expire after 7 days. (NFR-014 and ISD-007) | `files.py` and `routes/public.py` |
| Files are deleted 30 days after the order is closed. (ISD-008) | `cleanup.py` |
| Customer text and file names are data and not instructions. (ISD-009) | `prompts.py` |
| A status shows only when the order number and the phone match. (FR-047 and ISD-011) | `orders.find_order` |
| 30 messages a minute and 1000 copies at most. A daily LLM cost limit. (NFR-017 and ISD-012 and ISD-015) | `routes/chat.py` and `usage.py` |
| The order is saved before n8n hears of it. Events wait while n8n is down. (FR-039 and FR-045 and NFR-011) | `orders.py` and `outbox.py` |
| No phone numbers or email addresses in the logs. (NFR-019 and ISD-023) | `main.py` |
| Only n8n writes to the leads sheet. (NFR-020A and ISD-024) | `n8n/` |
| No card payments. (ISD-022) | Payment is at pickup or by bank transfer |
