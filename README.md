# TenderPilot Agent

A multi-stage, fully offline AI agent that reads EPC tender documents (ITB / RFQ
PDFs, English and Bahasa Indonesia) and turns them into bid-team deliverables:

- **Executive summary** (Markdown)
- **Compliance matrix** (styled Excel workbook)
- **Bid submission checklist** (Markdown)
- **Key dates calendar file** (.ics)
- **Go / No-Go score** (0-100) with weighted components and up to 7 reasoned red flags
- **Question answering** over the document, always with page citations

No paid API key is required. The engine is rule-based (regex + document structure),
runs on CPU, and works offline. An optional LLM extraction hook is stubbed behind an
environment variable (see [Optional LLM mode](#optional-llm-mode)).

Built as a portfolio project by Andika Pratama Zaid.

---

## Pipeline

```
 PDF (ITB/RFQ)
      |
      v
 [1] Parser (PyMuPDF)
     text + tables per page, section detection,
     page-numbered sentence index
      |
      v
 [2] Extraction specialists (rule-based, EN + ID)
     |- Commercial : structured facts {type, value, unit, page, source sentence}
     |               deadline, bid security, validity, performance security,
     |               LD + cap, payment terms, retention, advance, duration,
     |               contract value / HPS, currency, volumes
     |- Scope / Technical / HSE-Legal : classified requirement harvesting
     |- Project info : employer, project name, reference number
      |
      v
 [3] Compliance matrix builder
     one row per requirement: category, mandatory?, value/deadline,
     source page, risk level (rule-based), recommended action
      |
      v
 [4] Go/No-Go assessor
     5 weighted components (completeness 20, security & penalty burden 25,
     schedule realism 20, experience burden 15, payment terms 20)
     -> GO (>=75) / GO WITH NOTES (55-74) / NO-GO (<55) + red flags
      |
      v
 [5] Reporter + Q&A
     summary.md | matrix.xlsx | checklist.md | dates.ics | analysis.json
     Q&A: structured facts first, sentence search fallback, page citations
```

Risk rules in the matrix include: bid security above 3% of contract value = Medium;
LD rate above 0.1%/day with a cap above 10% = High; payment terms beyond 60 days =
Medium; performance security at or above 10% = Medium; retention above 5% = Medium;
bid validity of 180 days or more = Medium.

---

## Repository layout

```
tenderpilot-agent/
├── tenderpilot/          # the engine
│   ├── parser.py         # PDF -> structured pages, sections, sentences
│   ├── extractors.py     # 4 extraction specialists + optional LLM hook
│   ├── matrix.py         # compliance matrix + risk rules
│   ├── gonogo.py         # Go/No-Go scoring and red flags
│   ├── reporter.py       # Markdown / XLSX / checklist / .ics writers
│   ├── qa.py             # question answering with page citations
│   ├── pipeline.py       # end-to-end analysis
│   ├── cli.py            # command line interface
│   └── api.py            # FastAPI service
├── app.py                # Streamlit demo
├── samples/              # 5 test documents + ground-truth keys + SOURCES.md
├── outputs/              # real generated outputs for all 5 documents + evaluation.json
├── workflows/            # 3 importable n8n workflow JSONs
├── tests/                # pytest suite (7 tests)
├── docs/                 # EVALUATION.md, N8N.md
└── scripts/              # sample generator, workflow builder, evaluator
```

---

## Quickstart

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt

# CLI: analyse a tender PDF
.venv/bin/python -m tenderpilot.cli analyze samples/sample_1_epc_office_building.pdf --out outputs

# CLI: ask a question against a saved analysis
.venv/bin/python -m tenderpilot.cli ask outputs/sample_1_epc_office_building_analysis.json \
    "What is the bid security?"

# API
.venv/bin/uvicorn tenderpilot.api:app --port 8000

# Streamlit demo (upload -> results -> download Excel)
.venv/bin/streamlit run app.py

# Tests
.venv/bin/python -m pytest tests/ -q
```

---

## API example (real, captured from a live run)

```bash
curl -X POST http://localhost:8000/analyze \
  -F "file=@samples/sample_2_mining_haulage_services.pdf"
```

Response (trimmed):

```json
{
  "id": "13482ffb1f63",
  "file_name": "sample_2_mining_haulage_services.pdf",
  "page_count": 28,
  "matrix_rows": 162,
  "gonogo": {"score": 93.0, "recommendation": "GO", "...": "..."},
  "reports": {
    "summary_md":   "/report/13482ffb1f63?kind=summary_md",
    "matrix_xlsx":  "/report/13482ffb1f63?kind=matrix_xlsx",
    "checklist_md": "/report/13482ffb1f63?kind=checklist_md",
    "dates_ics":    "/report/13482ffb1f63?kind=dates_ics",
    "json":         "/report/13482ffb1f63?kind=json"
  }
}
```

```bash
curl -X POST http://localhost:8000/ask -H 'Content-Type: application/json' \
  -d '{"id": "13482ffb1f63", "question": "What is the bid security?"}'
```

```json
{"answer": "IDR 500,000,000 (page 5: \"...\")", "source": "structured_facts", "pages": [5]}
```

Endpoints: `GET /health` · `POST /analyze` (multipart PDF) ·
`GET /report/{id}?kind=summary_md|matrix_xlsx|checklist_md|dates_ics|json` ·
`POST /ask` with JSON body `{"id": ..., "question": ...}`.

---

## Evaluation (measured, misses included)

Five test documents: two fictional samples generated for this project (clearly
labelled SAMPLE / FICTIONAL, with planted ground truth) and three real public
tender documents issued in 2025. Ground-truth keys for the real documents were
built by reading them manually. Full detail: `docs/EVALUATION.md` and
`outputs/evaluation.json`.

| Document | Pages | Commercial fact recall | Requirement recall | Matrix precision vs key | Go/No-Go |
|---|---|---|---|---|---|
| sample_1_epc_office_building (fictional EPC) | 39 | 100% (14/14) | 68% (17/25) | 11% | 85.0 GO |
| sample_2_mining_haulage_services (fictional RFQ) | 28 | 93% (13/14) | 76% (19/25) | 11% | 93.0 GO |
| real_1_bpdlh_indonesia_rfb_2025 (World Bank RFB, EN) | 152 | 100% (6/6) | 25% (3/12) | 2% | 80.5 GO |
| real_2_kemdiktisaintek_dokpil_2025 (LKPP Dokpil, ID) | 219 | 62% (5/8) | 58% (7/12) | 5% | 78.0 GO |
| real_3_banten_dokpil_2025 (LKPP Dokpil, ID) | 63 | 83% (5/6) | 67% (8/12) | 17% | 72.5 GO WITH NOTES |

Read the numbers honestly:

- **Commercial fact extraction is the strong part** on clean documents (100% and
  93% on the fictional samples, 100% on the World Bank RFB whose Bid Data Sheet
  states values explicitly). On the Indonesian Dokpil it drops to 62-83%: the
  causes are concrete and documented in `docs/EVALUATION.md` (a bid security
  printed as "Rp . 6.654.364.560" defeats the money pattern; LD stated as the
  fraction "1/1000" has no percent sign to read; cover dates lack the issuance
  keywords the date extractor looks for).
- **Requirement recall is the weak part** (25-76%). The harvester keys on
  obligation verbs (shall / must / wajib / harus ...). Qualification lists in the
  LDK and in Section III of the World Bank SPD phrase many criteria as noun
  phrases without an obligation verb in the same sentence, and those are skipped.
- **Matrix precision vs key (2-17%) is a floor, not a true precision.** The keys
  list 12-25 requirements; the matrix harvests every obligation-like sentence
  (60-175 rows per document). Most unmatched rows are genuine requirements that
  are simply not in the small hand-built key. The figure is reported unadjusted
  rather than hidden.
- The one missed fictional fact is sample_2's 12-month extension option: the
  engine has no fact type for extension options yet.

### Test documents and sources

| Document | Issued | Source |
|---|---|---|
| Fictional ITB - 12-storey office building EPC (39 pp.) | generated 2026 | this repo, `scripts/generate_samples.py` |
| Fictional RFQ - nickel ore haulage services (28 pp.) | generated 2026 | this repo, `scripts/generate_samples.py` |
| BPDLH / Indonesian Environmental Fund - Request for Bids, Non-Consulting Services (Event Organizers, M4CR mangrove programme), RFB No. 057/BPDLH/POKJA.PROJECT/2025 (152 pp.) | 6 Oct 2025 | BPDLH procurement portal: https://webapi-bpdlh.kemenkeu.go.id/storage/procurement/file/2025/10/18/TxIBghoAcY2ZdPYORAHifh8uREUOTmZA3tTcqdpG.pdf |
| Kemdiktisaintek - Dokumen Pemilihan No. 1562.2/A6./-/LK.00.00/2-3/X/2025, SMA Unggul Garuda construction, East Belitung (219 pp.) | 23 Oct 2025 | PPID Kemdiktisaintek: https://admin-ppid.kemdiktisaintek.go.id/fs/uploads/dokumen-pbj/2026/sugar-beltim/tahap-pemilihan/49188eee-8d26-4cfc-b597-f623afdf0909.pdf |
| Banten Province - Dokumen Pemilihan No. 10053892000/DOKPIL/Pokja.345-DINDIKBUD-PK/BPBJ/2025, new school unit SMAN 9 Kota Serang (63 pp.) | 18 Jul 2025 | PPID Banten: https://ppid.bantenprov.go.id/storage/document/dokumen-persyaratan-proses-pemilihan-pembangunan-usb-sman-9-kota-serang-202510011054.pdf |

Two intended international sources could not be downloaded and are reported
rather than silently replaced: the complete Power Grid Bangladesh bidding
document (server terminated the connection) and the Nepal Department of Roads
SRCTIP document (behind the e-GP login). ADB listings found were 2-page
invitation notices, not full bidding documents. As a result all three real
documents are Indonesian - two LKPP Dokpil in Bahasa Indonesia and one World
Bank RFB in English. See `samples/SOURCES.md`.

---

## n8n automation

Three importable workflows in `workflows/` (setup guide: `docs/N8N.md`):

1. **Intake** - email inbox (IMAP), a watched Google Drive folder, or a webhook
   form upload -> `POST /analyze` -> hands off to Distribution.
2. **Distribution** - summary email to the BD team, Telegram notification,
   compliance matrix uploaded to Google Drive, calendar deadline events with
   H-7 / H-2 reminders, and one row appended to a Google Sheets tender log.
3. **Deadline Watch** - daily 08:00 schedule reads the tender log and escalates
   any tender whose deadline is within 7 days and whose status is still
   "undecided" to the Telegram group.

The JSONs were generated and validated programmatically (parse + node /
connection integrity) by `scripts/build_workflows.py`. Credential bindings and
the `REPLACE_WITH_*` placeholders must be set after import.

---

## Optional LLM mode

`extractors.llm_extract()` is a documented no-op skeleton. Set
`TENDERPILOT_LLM_API_KEY` to enable the integration point; without it the engine
runs purely on rules. The rule-based path is the tested, measured one - no
evaluation number in this README comes from an LLM.

---

## Limitations (stated plainly)

- Rule-based extraction: unusual phrasing, fractions instead of percents
  ("1/1000"), and idiosyncratic typesetting ("Rp . 6.654.364.560") cause misses,
  as measured above.
- Template documents (World Bank SPD) mix generic boilerplate with the filled
  data sheets; the extractor can surface template values next to the governing
  ones (e.g. bid validity "(56) days" from ITB text alongside the BDS value of
  21 days). Always check the cited page.
- In the LKPP/SPSE system the submission deadline and bid validity live in the
  portal schedule, not in the Dokpil PDF - the agent cannot extract what the
  document does not contain.
- The Banten document's published PDF ends at page 63 (start of the LDK); its
  SSKK is not part of the published file.
- Requirement harvesting depends on obligation verbs; noun-phrase criteria
  lists are under-harvested (see evaluation).
- Scanned-image PDFs without a text layer are not OCR'd.
- The Go/No-Go score is a screening aid with transparent rules, not a bidding
  decision. A human bid manager must make the final call.

## Disclaimer

The two sample documents are fictional and labelled as such on every page; any
company names in them are invented. The three real documents are public
procurement documents reproduced for evaluation purposes. TenderPilot is a
portfolio project and is not affiliated with BPDLH, Kemdiktisaintek, the Banten
provincial government, the World Bank, or LKPP.
