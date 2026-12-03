# Documents

| File | What it is |
| --- | --- |
| [requirements.md](requirements.md) | The SRS (ISO/IEC/IEEE 29148). Requirement IDs `FR-*` and `NFR-*` and test cases `TC-*`. |
| [industry_scope.md](industry_scope.md) | The Industry Scoping Document (ISD). The MUST and MUST NOT rules `ISD-*` and the scope of this release. |
| [how_to_run_and_test.md](how_to_run_and_test.md) | Local run and the automated tests. Which test case each test covers. |
| [deployment_guide.md](deployment_guide.md) | Manual deployment on a cloud VPS with Docker Compose and HTTPS. n8n set up and backups and updates. |
| [why_n8n.md](why_n8n.md) | Why the project uses n8n for the sheet and the emails. How the outbox keeps events safe. |
| [../n8n/README.md](../n8n/README.md) | The n8n workflows: import and credentials and the leads sheet columns. |

The SRS and the ISD are copies. Their paths to other files (such as `projects/chat/...` or `build/...`) point into the internship workspace. In this repo the team guides sit in `references/`.

## Team guides (copies)

| File | Used for |
| --- | --- |
| [references/how_to_build_achat_ai_agent.md](references/how_to_build_achat_ai_agent.md) | The chat AI agent build guide (REF-09). |
| [references/chat-ai-agent-security.md](references/chat-ai-agent-security.md) | Prompt injection and data leaks. The ISD cites it. |
| [references/ui_ux_design_brief.md](references/ui_ux_design_brief.md) | The design brief of the screens. |
| [references/cybergate_best_practices.md](references/cybergate_best_practices.md) | Git branch and tag names (REF-05). |
| [references/Release_Readiness_Guide.md](references/Release_Readiness_Guide.md) | How to decide if a release is ready (REF-06). |
| [references/Software_Requirements_Document_Guide.md](references/Software_Requirements_Document_Guide.md) | The SRS format. |
| [references/Software_QA_Document_Guide.md](references/Software_QA_Document_Guide.md) | The QA plan and test report formats (REF-03 and REF-04). |
| [references/agile_scrum_kanban_practices.md](references/agile_scrum_kanban_practices.md) | How the team works in one-week sprints. |

## Differences between the SRS and the code

Add these to the next version of the SRS.

**Design choices**

- **No `create_order` tool.** The agent cannot create an order. Only the "Confirm order" button on the summary card does (route `POST /api/chat/confirm`). So a prompt injection cannot place an order (FR-019 and ISD-021). The summary card has an id. Any change to a detail removes the card. So an old card cannot be confirmed (TC-009).
- **More tools.** `save_order_details` saves and checks each detail. `offer_choices` shows the answer buttons. `show_order_summary` shows the summary card. The code keeps the order state in `chats.draft`. The LLM sees it in the system prompt on every step.
- **The widget is a small loader and an iframe.** The SRS proposes React built into one JavaScript file. `web/public/widget.js` is about 3 KB of plain JavaScript (NFR-006). It adds the button and loads `/embed` of the web app in an iframe. So the website CSS cannot break the chat. The widget and the full page also share one chat component (FR-005).
- **Extra tables and columns.** `chats.token_hash` and `chats.draft` and `messages.cards` and `files.uploaded_at` and `files.deleted_at`. The `extras` table holds the double-sided and binding prices (FR-037). The `outbox` table holds n8n events while n8n is down (NFR-011). `orders` also keeps the size and binding and required date and the price breakdown.
- **Order numbers.** `CP-<year>-<order id>` such as `CP-2026-0001`. The number does not start again at 0001 each year.
- **Prices do not depend on the paper size.** The SRS price table has one price for each material and colour mode. Ask the printing team if A3 needs its own price (Appendix F).
- **Extras.** Double-sided printing adds a price for each printed page. Stapling and spiral binding add a price for each copy. The values are samples.
- **More than one file (FR-032).** A page range works with one file only. With more files every page of each file is printed.
- **DOCX page count (FR-030).** LibreOffice in the API image converts the file to PDF. If it fails the code reads the page count that Word saved in the file. A DOCX with macros is refused (ISD-027).
- **Phone numbers.** Only Sri Lankan numbers (`07XXXXXXXX` or `+94...`).
- **Weekly summary tab (FR-080).** It uses formulas in the Google Sheet. `n8n/README.md` lists them.
- **Staff passwords.** There is no reset email. The admin sets a new password on the staff page.

**ISD rules marked "Gap" that the code already covers**

- ISD-009: customer text and file names are data. The system prompt says so. File names are cleaned.
- ISD-015: a daily cost limit in the app (`DAILY_COST_LIMIT_USD`). Also set a spend limit in Google AI Studio.
- ISD-016: the greeting says that this is an AI assistant.
- ISD-017: a short privacy note under the chat.
- ISD-027: macros are refused. A file is opened only to count its pages.
- ISD-008 goes further: a file that never became part of an order is deleted 30 days after the upload.

ISD-025 and ISD-026 are rules for people. Share the leads sheet only with the printing team. Do not use leads for marketing without consent.

**Not checked yet**

- The real Gemini model. The tests use a scripted fake model. Run `scripts/run_chat_test_set.py` with a real key (TC-032 and TC-033).
- The n8n workflows in a real n8n server. Check each node after the import (`n8n/README.md`).
- LibreOffice page counts. Run TC-013 in Docker with a real DOCX file.
