#!/usr/bin/env python3
"""Build and validate the three n8n workflow templates for TenderPilot.

Workflows:
  1. tenderpilot_intake.json       - email / Drive / form intake -> POST /analyze
  2. tenderpilot_distribution.json - results -> email, Telegram, Drive, Calendar, Sheets log
  3. tenderpilot_deadline_watch.json - daily check of the tender log -> Telegram escalation

Run: .venv/bin/python scripts/build_workflows.py
"""
import json
import os
import uuid

OUT = os.path.join(os.path.dirname(__file__), "..", "workflows")


def nid():
    return str(uuid.uuid4())


def node(name, ntype, params, x, y, version=1):
    return {"parameters": params, "id": nid(), "name": name, "type": ntype,
            "typeVersion": version, "position": [x, y]}


def conn(*pairs):
    """pairs of (source_name, dest_name) using main output 0 -> input 0."""
    c = {}
    for src, dst in pairs:
        c.setdefault(src, {"main": [[]]})
        c[src]["main"][0].append({"node": dst, "type": "main", "index": 0})
    return c


# ---------------------------------------------------------------- workflow 1
w1_nodes = [
    node("Webhook - Form Upload", "n8n-nodes-base.webhook",
         {"httpMethod": "POST", "path": "tenderpilot/upload", "responseMode": "lastNode",
          "options": {}}, 240, 300, 2),
    node("Email Trigger - Tender Inbox", "n8n-nodes-base.emailReadImap",
         {"mailbox": "INBOX", "options": {"customEmailConfig": ""}}, 240, 120, 2),
    node("Google Drive Trigger - Tender Folder", "n8n-nodes-base.googleDriveTrigger",
         {"pollTimes": {"item": [{"mode": "everyMinute"}]},
          "event": "fileCreated"}, 240, 480, 1),
    node("POST /analyze (TenderPilot API)", "n8n-nodes-base.httpRequest",
         {"method": "POST", "url": "http://localhost:8000/analyze",
          "sendBody": True, "contentType": "multipart-form-data",
          "bodyParameters": {"parameters": [{"name": "file", "parameterType": "formBinaryData",
                                             "inputDataFieldName": "data"}]},
          "options": {"timeout": 600000}}, 520, 300, 4.2),
    node("Extract Result Fields", "n8n-nodes-base.set",
         {"assignments": {"assignments": [
             {"id": "a1", "name": "analysis_id", "type": "string", "value": "={{ $json.id }}"},
             {"id": "a2", "name": "file_name", "type": "string", "value": "={{ $json.file_name }}"},
             {"id": "a3", "name": "score", "type": "number", "value": "={{ $json.gonogo.score }}"},
             {"id": "a4", "name": "recommendation", "type": "string",
              "value": "={{ $json.gonogo.recommendation }}"}]},
          "options": {}}, 780, 300, 3.4),
    node("Run Distribution Workflow", "n8n-nodes-base.executeWorkflow",
         {"workflowId": {"value": "REPLACE_WITH_DISTRIBUTION_WORKFLOW_ID", "mode": "id"},
          "options": {"waitForSubWorkflow": True}}, 1040, 300, 1.1),
]
w1 = {"name": "TenderPilot 1 - Intake (Email/Drive/Form -> Analyze)",
      "nodes": w1_nodes,
      "connections": conn(
          ("Webhook - Form Upload", "POST /analyze (TenderPilot API)"),
          ("Email Trigger - Tender Inbox", "POST /analyze (TenderPilot API)"),
          ("Google Drive Trigger - Tender Folder", "POST /analyze (TenderPilot API)"),
          ("POST /analyze (TenderPilot API)", "Extract Result Fields"),
          ("Extract Result Fields", "Run Distribution Workflow")),
      "settings": {"executionOrder": "v1"}, "staticData": None, "pinData": {}}

# ---------------------------------------------------------------- workflow 2
w2_nodes = [
    node("When Called by Intake Workflow", "n8n-nodes-base.executeWorkflowTrigger",
         {"inputSource": "workflowInputs"}, 240, 320, 1.1),
    node("Send Summary Email to BD Team", "n8n-nodes-base.emailSend",
         {"fromEmail": "tenderpilot@yourcompany.example", "toEmail": "bd-team@yourcompany.example",
          "subject": "=TenderPilot: {{ $json.file_name }} - {{ $json.recommendation }} ({{ $json.score }})",
          "emailType": "text",
          "text": "=Analysis {{ $json.analysis_id }} finished. Download the compliance matrix and summary from the report links in the analysis JSON.",
          "options": {}}, 500, 200, 2.1),
    node("Telegram - Notify BD Group", "n8n-nodes-base.telegram",
         {"chatId": "REPLACE_WITH_CHAT_ID",
          "text": "=TenderPilot analysed {{ $json.file_name }}: {{ $json.recommendation }} (score {{ $json.score }}). Analysis ID {{ $json.analysis_id }}.",
          "additionalFields": {}}, 500, 380, 1.2),
    node("GET Matrix XLSX from API", "n8n-nodes-base.httpRequest",
         {"method": "GET",
          "url": "=http://localhost:8000/report/{{ $json.analysis_id }}?kind=matrix_xlsx",
          "options": {"response": {"responseFormat": "file"}}}, 500, 560, 4.2),
    node("Google Drive - Upload Matrix", "n8n-nodes-base.googleDrive",
         {"operation": "upload", "name": "=TenderPilot_{{ $json.file_name }}_matrix.xlsx",
          "folderId": {"value": "REPLACE_WITH_DRIVE_FOLDER_ID", "mode": "id"}}, 780, 560, 3),
    node("Google Calendar - Create Deadline Events", "n8n-nodes-base.googleCalendar",
         {"operation": "create",
          "calendar": {"value": "REPLACE_WITH_CALENDAR_ID", "mode": "id"},
          "summary": "=BID DEADLINE - {{ $json.file_name }}",
          "description": "=Created by TenderPilot from the .ics key dates of analysis {{ $json.analysis_id }}. Import the generated .ics for all dates (deadline, pre-bid meeting) with H-7 and H-2 reminders.",
          "additionalFields": {"reminders": {"useDefaultReminders": False,
                                             "reminder": [{"method": "popup", "minutes": 10080},
                                                          {"method": "popup", "minutes": 2880}]}}},
         780, 200, 1.3),
    node("Google Sheets - Append Tender Log", "n8n-nodes-base.googleSheets",
         {"operation": "append",
          "documentId": {"value": "REPLACE_WITH_SHEET_ID", "mode": "id"},
          "sheetName": "Tender Log",
          "columns": {"mappingMode": "defineBelow",
                      "value": {"file_name": "={{ $json.file_name }}",
                                "analysis_id": "={{ $json.analysis_id }}",
                                "score": "={{ $json.score }}",
                                "recommendation": "={{ $json.recommendation }}",
                                "status": "undecided"}}}, 780, 380, 4.2),
]
w2 = {"name": "TenderPilot 2 - Distribution (Email/Telegram/Drive/Calendar/Sheets)",
      "nodes": w2_nodes,
      "connections": conn(
          ("When Called by Intake Workflow", "Send Summary Email to BD Team"),
          ("When Called by Intake Workflow", "Telegram - Notify BD Group"),
          ("When Called by Intake Workflow", "GET Matrix XLSX from API"),
          ("When Called by Intake Workflow", "Google Calendar - Create Deadline Events"),
          ("When Called by Intake Workflow", "Google Sheets - Append Tender Log"),
          ("GET Matrix XLSX from API", "Google Drive - Upload Matrix")),
      "settings": {"executionOrder": "v1"}, "staticData": None, "pinData": {}}

# ---------------------------------------------------------------- workflow 3
w3_nodes = [
    node("Schedule - Daily 08:00", "n8n-nodes-base.scheduleTrigger",
         {"rule": {"interval": [{"field": "cronExpression", "expression": "0 8 * * *"}]}}, 240, 300, 1.2),
    node("Google Sheets - Read Tender Log", "n8n-nodes-base.googleSheets",
         {"operation": "read",
          "documentId": {"value": "REPLACE_WITH_SHEET_ID", "mode": "id"},
          "sheetName": "Tender Log"}, 480, 300, 4.2),
    node("Filter - Deadline <= 7 days & Undecided", "n8n-nodes-base.code",
         {"jsCode": ("const now = new Date();\n"
                     "return items.filter(it => {\n"
                     "  const d = new Date(it.json.deadline);\n"
                     "  const days = (d - now) / 86400000;\n"
                     "  return days >= 0 && days <= 7 && (it.json.status || '').toLowerCase() === 'undecided';\n"
                     "});")}, 740, 300, 2),
    node("IF - Any Urgent Tender", "n8n-nodes-base.if",
         {"conditions": {"options": {"caseSensitive": True},
                         "conditions": [{"leftValue": "={{ $json.file_name }}", "rightValue": "",
                                         "operator": {"type": "string", "operation": "notEmpty"}}],
                         "combinator": "and"}}, 980, 300, 2.2),
    node("Telegram - Escalate to BD Group", "n8n-nodes-base.telegram",
         {"chatId": "REPLACE_WITH_CHAT_ID",
          "text": "=REMINDER: tender {{ $json.file_name }} (score {{ $json.score }}, {{ $json.recommendation }}) reaches its submission deadline on {{ $json.deadline }} and is still UNDECIDED. Please decide today.",
          "additionalFields": {}}, 1240, 220, 1.2),
]
w3 = {"name": "TenderPilot 3 - Deadline Watch (Daily Escalation)",
      "nodes": w3_nodes,
      "connections": conn(
          ("Schedule - Daily 08:00", "Google Sheets - Read Tender Log"),
          ("Google Sheets - Read Tender Log", "Filter - Deadline <= 7 days & Undecided"),
          ("Filter - Deadline <= 7 days & Undecided", "IF - Any Urgent Tender"),
          ("IF - Any Urgent Tender", "Telegram - Escalate to BD Group")),
      "settings": {"executionOrder": "v1"}, "staticData": None, "pinData": {}}


def validate(wf):
    names = [n["name"] for n in wf["nodes"]]
    assert len(names) == len(set(names)), "duplicate node names"
    ids = [n["id"] for n in wf["nodes"]]
    assert len(ids) == len(set(ids)), "duplicate node ids"
    for src, conns in wf["connections"].items():
        assert src in names, f"unknown source {src}"
        for out in conns["main"]:
            for link in out:
                assert link["node"] in names, f"unknown target {link['node']}"
    for n in wf["nodes"]:
        assert n["type"].startswith("n8n-nodes-base."), n["type"]
        assert isinstance(n["position"], list) and len(n["position"]) == 2
    return True


def main():
    os.makedirs(OUT, exist_ok=True)
    for fname, wf in [("tenderpilot_intake.json", w1),
                      ("tenderpilot_distribution.json", w2),
                      ("tenderpilot_deadline_watch.json", w3)]:
        validate(wf)
        path = os.path.join(OUT, fname)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(wf, fh, indent=2)
        # re-parse to prove the file is valid JSON
        with open(path, encoding="utf-8") as fh:
            json.load(fh)
        print(f"{fname}: {len(wf['nodes'])} nodes, connections valid")


if __name__ == "__main__":
    main()
