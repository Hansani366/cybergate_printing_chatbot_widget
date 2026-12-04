# Deployment guide

The first release uses manual deployment with Docker Compose (SRS section 3.6). There is no CI/CD yet.

## 1. What runs where

| Part | Where |
| --- | --- |
| `db` (PostgreSQL 16) and `api` and `web` and `nginx` | Docker Compose on the cloud VPS |
| Host Nginx with a Certbot certificate | The VPS. It adds HTTPS and sends traffic to `127.0.0.1:8050`. |
| n8n workflows | The company n8n server (`n8n/`) |
| Leads sheet | Google Sheets of the printing team |
| Widget script tag | The Cybergate website |

## 2. First deployment

1. Point a subdomain (for example `print.example.lk`) to the VPS.
2. Install Docker and the Compose plugin and Nginx and Certbot on the VPS.
3. Clone the release tag. Tags follow the Cybergate naming rules (`docs/references/cybergate_best_practices.md`).

   ```bash
   git clone --branch v1.0.0 <repo-url> /opt/printing-order-chatbot
   cd /opt/printing-order-chatbot
   cp sample.env .env
   ```

4. Fill in `.env`. Make `POSTGRES_PASSWORD` and `JWT_SECRET` and `N8N_WEBHOOK_SECRET` long and random (`openssl rand -hex 32`). Set `APP_URL` to the public URL. Set `WIDGET_ALLOWED_ORIGINS` to the website addresses.
5. Start the system and create the first admin:

   ```bash
   docker compose up -d --build
   docker compose exec api python -m printing_api create-admin admin@example.lk
   ```

6. Add the host Nginx site. `proxy_buffering off` is needed for the reply stream.

   ```nginx
   server {
       server_name print.example.lk;
       client_max_body_size 26m;

       location / {
           proxy_pass http://127.0.0.1:8050;
           proxy_http_version 1.1;
           proxy_set_header Connection "";
           proxy_buffering off;
           proxy_read_timeout 120s;
           proxy_set_header Host $host;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

7. Get the certificate. Certbot also adds the redirect from `http://` to `https://` (NFR-013).

   ```bash
   sudo certbot --nginx -d print.example.lk
   ```

8. Log in at `/admin`. Load the real materials and prices of the printing team. Turn off the sample materials that the team does not use.
9. Set up n8n (`n8n/README.md`). Put the webhook URL and the secret in `.env` and run `docker compose up -d api`.
10. Set a monthly spend limit for the Gemini API key in Google AI Studio (ISD-015).

## 3. Add the widget to the website

Ask the website team to add this line before `</body>` on the pages that should show the chat:

```html
<script src="https://print.example.lk/widget.js" async></script>
```

`data-color="#0f4c75"` on the tag changes the button colour. The website address must be in `WIDGET_ALLOWED_ORIGINS`. Otherwise the browser blocks the chat frame. The web container reads it when it starts. Restart it after you change it: `docker compose up -d web`.

## 4. Check after each deployment

- [ ] `https://print.example.lk/api/health` returns `{"ok": true}`.
- [ ] Place a test order with a small PDF. Use a test email address.
- [ ] The team email and the customer email arrive. The leads sheet has the row.
- [ ] Do a price check. The sheet has an "Unconverted" row.
- [ ] `docker compose logs api | grep -c 07` shows no phone numbers (NFR-019).
- [ ] Cancel the test order on the admin page.

## 5. Backups (NFR-012)

`scripts/backup.sh` dumps the database and packs the uploaded files. It keeps 14 days. Add it to cron:

```bash
30 2 * * * cd /opt/printing-order-chatbot && ./scripts/backup.sh >> backups/backup.log 2>&1
```

Restore the database:

```bash
gunzip -c backups/db_<stamp>.sql.gz | docker compose exec -T db psql -U printing -d printing
```

## 6. Daily checks (maintenance)

- The n8n execution list. Failed runs also email the Tech Lead (FR-044).
- The `outbox` table. Rows with `failed = true` need a person. Rows that wait mean n8n is down.

  ```bash
  docker compose exec db psql -U printing -d printing -c "select id, event, attempts, last_error from outbox where sent_at is null"
  ```

- The LLM cost on the admin Usage page (FR-059).
- Files are deleted 30 days after an order is Completed or Cancelled. The API does this every hour (ISD-008).

## 7. Update to a new release

```bash
cd /opt/printing-order-chatbot
git fetch --tags
git checkout v1.0.1
docker compose up -d --build
```

The API creates new tables at start. It does not change existing tables. There is no Alembic yet. Add it before the first change to an existing table.
