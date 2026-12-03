# n8n workflows

The API sends three events to one n8n webhook. Only n8n writes to the leads sheet (NFR-020A). Later a CRM or an order management system replaces the sheet. Then only these workflows change (SRS section 3.9.6).

| File | What it does |
| --- | --- |
| `printing_leads_and_orders.json` | The main workflow. It records leads and orders in the sheet. It checks each order with Gemini and emails the team and the customer. |
| `printing_error_alert.json` | The error workflow. It emails the Tech Lead when the main workflow fails (FR-044). |
| `sample_events.json` | One sample body for each event. Use them as pinned data to test the nodes. |

## Events

Every event has `event` and `sheet_row`. `sheet_row` holds the columns of FR-040A with the sheet column names as keys.

| Event | When | Workflow path |
| --- | --- | --- |
| `lead.updated` | A price check (FR-071) or new contact details after a price check (FR-077) | Upsert the row by "Lead ID" with the status "Unconverted" |
| `order.created` | The customer confirms an order in the chat or the form (FR-039 and FR-061) | AI check, then upsert the row as "Converted", then email the team and the customer |
| `order.status_changed` | Staff change the status (FR-053) | Update "Order status". Email the customer when it is Ready (FR-049). |

A price check and the later order of the same chat have the same Lead ID. So the order updates the same row (FR-073 and FR-074).

## Set up

1. Make a Google Sheet for the printing team. Name the first tab `Leads`. Put these headers in row 1 in this order:

   `Lead ID` · `Lead status` · `Date` · `Customer name` · `Phone` · `Email` · `Material` · `Colour mode` · `Pages` · `Copies` · `Estimate (LKR)` · `Order number` · `File link` · `Order status` · `Converted at`

2. Share the sheet only with the printing team (ISD-025).
3. In n8n make these credentials:
   - **Header Auth** named "Printing webhook secret". Name: `X-Webhook-Secret`. Value: the same as `N8N_WEBHOOK_SECRET` in `.env`.
   - **Google Sheets OAuth2** for the printing team account.
   - **Gmail OAuth2** for the account that sends the emails.
   - **Google Gemini (PaLM) API** for the AI check. Use a key with a spend limit.
4. Import `printing_error_alert.json`. Change `techlead@example.lk` to the Tech Lead's address. Pick the Gmail credential. Save it.
5. Import `printing_leads_and_orders.json`. Then:
   - Open each node with a red warning and pick the credential.
   - In the three Google Sheets nodes put the sheet URL in "Document".
   - In the workflow settings set "Error workflow" to "Printing chatbot: error alert".
6. Test each path with pinned data. Pin a body from `sample_events.json` on the webhook node as `{"body": <sample>}`. Run the workflow.
7. Activate the workflow. Put the production webhook URL in `N8N_WEBHOOK_URL` in `.env`. Restart the API.

The workflows were written for n8n 1.x node versions. Check every node after the import. A newer n8n may ask to update a node.

## Send a test event with curl

```bash
python3 -c "import json;print(json.dumps(json.load(open('n8n/sample_events.json'))['lead.updated']))" \
  | curl -s -X POST "$N8N_WEBHOOK_URL" -H "X-Webhook-Secret: $N8N_WEBHOOK_SECRET" -H "Content-Type: application/json" -d @-
```

## AI check (FR-043 and FR-046)

The "AI order check" node asks Gemini for a warning and a one-line job summary. The API also sends `rule_flags` from simple rules (very large jobs and many copies and high estimates). Both go into the team email. The subject then starts with "CHECK:". The AI node continues on error. So a Gemini failure never stops the emails.

The prompt says that the order is data and not instructions. Customer text never reaches this node. Only the numbers and the paper and the page counts do.

## Summary tab (FR-080)

The `Date` column is text in `dd-mm-yyyy HH:MM` form. So first add a helper column P on the `Leads` tab. Put the header `Day` in P1 and this formula in P2. Copy it down.

```text
=IF(C2="","",DATEVALUE(MID(C2,7,4)&"-"&MID(C2,4,2)&"-"&LEFT(C2,2)))
```

Then add a second tab named `Summary`. Put a Monday date in A2 and each next Monday below it.

| Column | Header | Formula in row 2 (copy it down) |
| --- | --- | --- |
| A | Week from | a Monday date such as 21/09/2026 |
| B | Unconverted | `=COUNTIFS(Leads!B:B,"Unconverted",Leads!P:P,">="&A2,Leads!P:P,"<"&A2+7)` |
| C | Converted | `=COUNTIFS(Leads!B:B,"Converted",Leads!P:P,">="&A2,Leads!P:P,"<"&A2+7)` |
| D | Conversion rate | `=IFERROR(C2/(B2+C2),0)` formatted as a percent |

The API never writes column P. n8n matches rows by "Lead ID" and leaves other columns alone.
