# Why this project uses n8n

The n8n workflows do the work after the backend saves a lead or an order. They write to the Google Sheet and send the emails. The backend never does this work itself. This is a deliberate design choice.

## What n8n does

The API sends three events to one n8n webhook. [../n8n/README.md](../n8n/README.md) has the full details.

| Event | When | What n8n does |
| --- | --- | --- |
| `lead.updated` | A customer checks a price. | Adds or updates the lead row in the sheet as "Unconverted". |
| `order.created` | The customer confirms an order. | Checks the order with Gemini. Marks the row "Converted". Emails the printing team and the customer. |
| `order.status_changed` | Staff change the order status. | Updates the row. Emails the customer when the order is Ready. |

The same workflow has an Error Trigger branch. It emails the Tech Lead when a node fails (FR-044). So the whole workflow is one JSON file ([printing_leads_and_orders.json](../n8n/printing_leads_and_orders.json)).

## Why n8n and not backend code

1. **A Cybergate rule requires it.** ISD-024 and NFR-020A say that the chatbot backend must not write to Google Sheets. Only the n8n workflow writes there.
2. **The sheet will change later.** A later release replaces the sheet with a CRM or an order system (SRS section 3.9.6). Then only the n8n workflows change. The API keeps sending the same events.
3. **The credentials stay out of the app.** The Google Sheets and Gmail and Gemini credentials live in n8n (ISD-014). The backend never holds Google tokens.
4. **The printing team works from the sheet and the emails.** The ISD lists the n8n workflow with emails in the "Build" group for this reason. Staff can change the email text or the sheet steps in n8n. No code release is needed.

## How it stays reliable

ISD-013 says that the order must be saved in PostgreSQL before the n8n call. So `orders.enqueue()` writes an outbox row in the same transaction as the order. [outbox.py](../backend/src/printing_api/outbox.py) then sends the rows to n8n in order. Each row gets 3 tries. If n8n is down the events wait in the outbox. They go out when n8n is back. So no order is lost.
