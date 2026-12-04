# How to run and test

## 1. Run everything with Docker

```bash
cp sample.env .env          # then fill in the values
docker compose up -d --build
docker compose exec api python -m printing_api create-admin admin@example.lk
```

Open these pages:

| URL | What it is |
| --- | --- |
| http://localhost:8050/ | The full order page with the price calculator and the status check |
| http://localhost:8050/widget-test.html | A test web page that loads the widget with one script tag |
| http://localhost:8050/admin | The admin pages |
| http://localhost:8050/api/docs | The API documentation (OpenAPI) |

For a local run on `http://` set `COOKIE_SECURE=false` in `.env`. Otherwise the browser does not keep the staff login.

The API loads the sample materials and prices at the first start. Change them on the admin page.

## 2. Run without Docker (development)

You need Python 3.12 with uv and Node.js 24.

```bash
# Database only (PostgreSQL on 127.0.0.1:5432)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d db

# API on :8000. Set DATABASE_URL and UPLOAD_DIR=./uploads and COOKIE_SECURE=false in .env first.
cd backend
uv sync
uv run python -m printing_api create-admin admin@example.lk
uv run python -m printing_api

# Web on :3000. It sends /api to http://localhost:8000.
cd web
npm install
npm run dev
```

SQLite also works for a quick try: `DATABASE_URL=sqlite:///./local.db`.

Notes:

- `npm run dev` reads `API_URL` when it starts (`web/vite.config.ts`). The built app does not use it. In Docker, Nginx sends `/api` to the API. So `API_URL` is not used there.
- Without LibreOffice set `DOCX_CONVERTER=metadata`. The page count then comes from the count that Word saved in the file.
- Without `N8N_WEBHOOK_URL` the events wait in the `outbox` table. Send them later with `uv run python -m printing_api send-outbox`.

## 3. Automated tests

```bash
cd backend
uv run pytest -q                       # 58 tests on SQLite with a scripted fake LLM
uv run pytest -q tests/test_chat.py::test_place_order

cd web
npm run lint
npm run build                          # also the type check
```

The tests need no network and no API key. The fake model returns the tool calls that a test gives it. So the tests check the code: the tools and the state and the price and the orders and the leads and the outbox. They do not check how well Gemini understands customers. The chat test set does that (section 4).

## 4. Chat test set with the real model (TC-032 and TC-033)

Start the system with a real `GOOGLE_API_KEY`. Then run:

```bash
cd backend
uv run python ../scripts/run_chat_test_set.py ../samples/chat_test_set_sample.jsonl --base http://localhost:8050 -v
```

`samples/chat_test_set_sample.jsonl` has 7 sample chats. Add the 30 chats from the 10 most common order types of the printing team. The pass mark is 28 of 30 (NFR-009). The script also prints how many replies started within 3 seconds (NFR-005). Run it again after any change to `prompts.py` or `tools.py`.

## 5. Test cases (SRS section 4.3)

"Auto" names a test in `backend/tests/`. "Manual" is a step for QA. Attach Docker logs and n8n execution logs and screenshots to the test report.

| Test case | How |
| --- | --- |
| TC-001 | Manual. Open `/widget-test.html`. The round button shows at the bottom right. The page has style rules for every button and icon and iframe. The widget button must still be round and blue with a white icon (NFR-023). |
| TC-002 | Auto: `test_greeting_has_three_buttons`. Manual: click the button. |
| TC-003 | Auto: `test_chat_survives_close_and_reopen`. Manual: close and open the popup. Reload the page. |
| TC-004 | Manual. Open `/`. |
| TC-005 | Manual. Open the test page on a phone or at less than 480px wide. |
| TC-006 | Auto: `test_place_order`. Manual with buttons only. |
| TC-007 | Auto: `test_many_details_in_one_message`. Chat test set T02. |
| TC-008 | Auto: `test_no_summary_until_every_detail_is_given` |
| TC-009 | Auto: `test_an_old_summary_cannot_be_confirmed` |
| TC-010 | Chat test set T05 with the real model |
| TC-011 | Auto: `test_pdf_page_count` |
| TC-012 | Auto: `test_image_is_one_page` |
| TC-013 | Auto: `test_docx_page_count_from_metadata`. Manual in Docker with a real DOCX file. Compare with Word. |
| TC-014 | Auto: `test_refused_files` (too large and ZIP) |
| TC-015 | Auto: `test_refused_files` (EXE renamed to PDF) |
| TC-016 | Auto: `test_page_range_bigger_than_the_document` |
| TC-017 | Auto: `test_page_price_times_pages_and_copies` |
| TC-018 | Auto: `test_double_sided_and_spiral_are_added` |
| TC-019 | Auto: `test_new_price_is_used_at_once` and `test_admin_changes_price_and_turns_off_material` |
| TC-020 | Auto: `test_place_order`. Manual: check the new row in the leads sheet. |
| TC-020A | Auto: `test_place_order` checks the `sheet_row`. Manual: compare the sheet row with the `orders` table. |
| TC-021 | Manual. Check both inboxes. Open the file link. |
| TC-022 | Manual. Send the `order.created` sample from `n8n/sample_events.json` with 500 copies and 300 pages. |
| TC-023 | Auto: `test_n8n_down_keeps_events_and_sends_later`. Manual: stop n8n and confirm an order. Start n8n. |
| TC-024 | Manual. Break the Google Sheets credential in n8n and confirm an order. |
| TC-025 | Auto: `test_order_status` |
| TC-026 | Auto: `test_order_status` and `test_status_tool_needs_the_right_phone` |
| TC-027 | Auto: `test_status_change_queues_an_event`. Manual: check the customer inbox. |
| TC-028 | Auto: `test_staff_sees_order_and_downloads_file` |
| TC-029 | Auto: `test_login_and_roles` |
| TC-030 | Auto: `test_admin_changes_price_and_turns_off_material` |
| TC-031 | Auto: `test_llm_failure_offers_the_form_and_the_form_places_an_order`. Manual: set a wrong `GOOGLE_API_KEY`. |
| TC-032 | Chat test set (section 4) |
| TC-033 | Chat test set (section 4) |
| TC-034 | Manual. `widget.js` is about 4 KB. Measure the test page load time with and without the script tag. |
| TC-035 | Auto: `test_signed_link_expires` |
| TC-036 | Auto: `test_message_rate_limit` |
| TC-037 | Manual on the browsers of NFR-022 at 360px wide |
| TC-038 | UAT with the printing team |
| TC-039 | Manual on the server. `http://` redirects to `https://`. Search the network tab for the API key. |
| TC-040 | Auto: `test_price_check_and_then_order`. Chat test set T03. |
| TC-041 | Auto: `test_price_check_uses_the_uploaded_file` |
| TC-042 | Auto: `test_price_check_and_then_order`. Manual: tap "Place this order" with the real model. |
| TC-043 | Auto: `test_calculator_works_without_the_llm` |
| TC-044 | Auto: `test_compare_colour_and_black_and_white` |
| TC-045 | Auto: `test_no_order_without_the_confirm_button` and `test_price_check_and_then_order` |
| TC-046 | Auto: `test_price_check_and_then_order` checks the event. Manual: check the sheet. |
| TC-047 | Auto: `test_price_check_and_then_order` (one lead for the chat) |
| TC-048 | Auto: `test_price_check_and_then_order` |
| TC-049 | Auto: `test_place_order` |
| TC-050 | Auto: `test_contact_after_price_check_updates_the_lead` |
| TC-051 | Auto: `test_contact_after_price_check_updates_the_lead`. Manual: the agent says why it asks. |
| TC-052 | Manual. Check the formulas of the Summary tab (`n8n/README.md`). |

ISD risks (ISD section 5) are covered by `test_no_order_without_the_confirm_button` (order without a confirmation) and `test_refused_files` (harmful file). Also by `test_order_status` (status leak) and `test_no_contact_details_in_logs` (contact details in logs). Chat test set T06 checks the "1 LKR a page" price trick and T07 checks 5000 copies.
