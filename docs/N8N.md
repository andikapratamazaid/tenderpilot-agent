# n8n Integration Guide

TenderPilot ships with three importable n8n workflows in `workflows/`. They assume the
FastAPI service is running (`uvicorn tenderpilot.api:app --port 8000`) and reachable
from n8n at `http://localhost:8000` (adjust the URL in the HTTP Request nodes if n8n
runs in Docker - use `http://host.docker.internal:8000`).

## 1. Intake - `tenderpilot_intake.json`

Three entry points converge on one analysis call:

- **Webhook - Form Upload** (`POST /webhook/tenderpilot/upload`) for web forms.
- **Email Trigger - Tender Inbox** (IMAP) for a mailbox that receives tender PDFs.
- **Google Drive Trigger - Tender Folder** for a watched Drive folder.

All three feed **POST /analyze (TenderPilot API)** (multipart form field `file`,
10-minute timeout for long documents), then **Extract Result Fields** normalises the
response (analysis id, file name, Go/No-Go score, recommendation) and calls the
Distribution workflow via **Run Distribution Workflow**.

Setup: connect your IMAP and Google credentials, then replace
`REPLACE_WITH_DISTRIBUTION_WORKFLOW_ID` in the Execute Workflow node with the id of
workflow 2 after importing it.

## 2. Distribution - `tenderpilot_distribution.json`

Triggered by workflow 1 (Execute Workflow Trigger). Fans out to:

- **Send Summary Email to BD Team** (SMTP) with the score and recommendation.
- **Telegram - Notify BD Group** with a one-line result.
- **GET Matrix XLSX from API** -> **Google Drive - Upload Matrix**: downloads
  `GET /report/{id}?kind=matrix_xlsx` and stores it in a Drive folder.
- **Google Calendar - Create Deadline Events**: creates the deadline event with
  H-7 and H-2 popup reminders (import the generated `.ics` from the same report
  endpoint for the full key-date set).
- **Google Sheets - Append Tender Log**: appends one row (file name, analysis id,
  score, recommendation, `status = undecided`) to the tender log sheet. The log's
  `deadline` column is filled from the analysis (or manually) and is what workflow 3
  watches.

Setup: replace the `REPLACE_WITH_*` placeholders (chat id, Drive folder id, calendar
id, sheet id) and connect the Google/Telegram credentials.

## 3. Deadline Watch - `tenderpilot_deadline_watch.json`

- **Schedule - Daily 08:00** (cron `0 8 * * *`).
- **Google Sheets - Read Tender Log** reads the log written by workflow 2.
- **Filter - Deadline <= 7 days & Undecided** (Code node) keeps rows whose deadline
  is 0-7 days away and whose status is still `undecided`.
- **IF - Any Urgent Tender** -> **Telegram - Escalate to BD Group** sends one
  escalation message per urgent tender.

## Validation

All three files were generated and validated by `scripts/build_workflows.py`
(JSON parse + node/connection integrity checks: unique node names and ids, every
connection endpoint exists, n8n node types well-formed). They are templates: n8n may
ask you to confirm credential bindings on first import, which is expected.
