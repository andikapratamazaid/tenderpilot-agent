"""TenderPilot FastAPI service.

Endpoints:
  GET  /health
  POST /analyze            (multipart PDF upload) -> analysis JSON + report ids
  GET  /report/{id}        ?kind=summary|matrix|checklist|ics|json -> file download
  POST /ask                {id, question} -> answer with page citations

Run:  uvicorn tenderpilot.api:app --port 8000
"""
import json
import os
import shutil
import tempfile
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from .pipeline import analyze
from . import reporter, qa as qa_mod

app = FastAPI(title="TenderPilot Agent API", version="1.0.0")
STORE = {}  # id -> {result, dir}
BASE_OUT = os.environ.get("TENDERPILOT_OUT", os.path.join(tempfile.gettempdir(), "tenderpilot_api"))


class AskBody(BaseModel):
    id: str
    question: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "tenderpilot-agent", "version": "1.0.0"}


@app.post("/analyze")
async def analyze_endpoint(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted.")
    rid = uuid.uuid4().hex[:12]
    workdir = os.path.join(BASE_OUT, rid)
    os.makedirs(workdir, exist_ok=True)
    pdf_path = os.path.join(workdir, file.filename)
    with open(pdf_path, "wb") as fh:
        shutil.copyfileobj(file.file, fh)
    try:
        result = analyze(pdf_path)
    except Exception as e:
        raise HTTPException(422, f"Failed to parse PDF: {e}")
    paths = reporter.save_all(result, workdir)
    result["meta"]["_pdf_path"] = pdf_path
    jpath = os.path.join(workdir, "analysis.json")
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump({k: v for k, v in result.items() if not k.startswith("_")}, fh,
                  indent=2, ensure_ascii=False)
    paths["json"] = jpath
    STORE[rid] = {"result": result, "dir": workdir, "paths": paths}
    return JSONResponse({
        "id": rid,
        "file_name": result["meta"]["file_name"],
        "page_count": result["meta"]["page_count"],
        "project_info": result["meta"]["project_info"],
        "facts": result["facts"],
        "matrix_rows": len(result["matrix"]),
        "gonogo": result["gonogo"],
        "reports": {k: f"/report/{rid}?kind={k}" for k in
                    ("summary_md", "matrix_xlsx", "checklist_md", "dates_ics", "json")},
    })


@app.get("/report/{rid}")
def report(rid: str, kind: str = Query("summary_md")):
    item = STORE.get(rid)
    if not item:
        # try disk (service restart)
        workdir = os.path.join(BASE_OUT, rid)
        if not os.path.isdir(workdir):
            raise HTTPException(404, "Unknown analysis id.")
        raise HTTPException(404, "Analysis not in memory; re-run /analyze.")
    keymap = {"summary": "summary_md", "summary_md": "summary_md", "matrix": "matrix_xlsx",
              "matrix_xlsx": "matrix_xlsx", "checklist": "checklist_md",
              "checklist_md": "checklist_md", "ics": "dates_ics", "dates_ics": "dates_ics",
              "json": "json"}
    key = keymap.get(kind)
    if not key or key not in item["paths"]:
        raise HTTPException(400, f"Unknown report kind: {kind}")
    return FileResponse(item["paths"][key], filename=os.path.basename(item["paths"][key]))


@app.post("/ask")
def ask(body: AskBody):
    item = STORE.get(body.id)
    if not item:
        raise HTTPException(404, "Unknown analysis id.")
    return qa_mod.answer(item["result"], body.question)
