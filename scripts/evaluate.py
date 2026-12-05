#!/usr/bin/env python3
"""Evaluate TenderPilot against the ground-truth keys of all five documents.

Metrics (reported honestly, misses included):
  * commercial fact recall  - share of key facts found by the extractor
  * requirement recall      - share of key requirements present in the matrix
  * matrix precision        - share of extracted requirement rows that match a
                              key requirement (rows beyond the key set lower it)

Usage: .venv/bin/python scripts/evaluate.py
Writes: outputs/evaluation.json and docs/EVALUATION.md
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tenderpilot.pipeline import analyze  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
DOCS = [
    ("sample_1_epc_office_building", "sample_1_epc_office_building.key.json"),
    ("sample_2_mining_haulage_services", "sample_2_mining_haulage_services.key.json"),
    ("real_1_bpdlh_indonesia_rfb_2025", "real_1_bpdlh_indonesia_rfb_2025.key.json"),
    ("real_2_kemdiktisaintek_dokpil_2025", "real_2_kemdiktisaintek_dokpil_2025.key.json"),
    ("real_3_banten_dokpil_2025", "real_3_banten_dokpil_2025.key.json"),
]


def norm(text):
    return re.sub(r"[^a-z0-9]+", "", str(text).lower())


def fact_found(key_fact, facts):
    for f in facts:
        if f["type"] != key_fact["type"]:
            continue
        hay = norm(f["value"]) + "|" + norm(f["sentence"])
        for m in key_fact["match"]:
            if norm(m) in hay:
                return f
    return None


def main():
    results = []
    for stem, keyfile in DOCS:
        pdf = os.path.join(ROOT, "samples", stem + ".pdf")
        with open(os.path.join(ROOT, "samples", keyfile), encoding="utf-8") as fh:
            key = json.load(fh)
        print(f"Analysing {stem} ...", flush=True)
        result = analyze(pdf)
        facts = result["facts"]
        req_rows = [r for r in result["matrix"] if not r.get("fact_type")]

        fact_detail = []
        for kf in key["commercial_facts"]:
            hit = fact_found(kf, facts)
            fact_detail.append({"key": kf["key"], "type": kf["type"],
                                "expected": kf["value"], "found": bool(hit),
                                "found_value": hit["value"] if hit else None,
                                "page": hit["page"] if hit else None})
        fact_recall = sum(d["found"] for d in fact_detail) / max(len(fact_detail), 1)

        req_detail = []
        matched_rows = set()
        for kr in key["requirements"]:
            sig = norm(kr["signature"])
            hit_idx = None
            for i, row in enumerate(req_rows):
                if sig in norm(row["requirement"]):
                    hit_idx = i
                    break
            if hit_idx is not None:
                matched_rows.add(hit_idx)
            req_detail.append({"id": kr["id"], "signature": kr["signature"],
                               "found": hit_idx is not None})
        req_recall = sum(d["found"] for d in req_detail) / max(len(req_detail), 1)
        precision = len(matched_rows) / max(len(req_rows), 1)

        results.append({
            "doc": stem, "title": key.get("title", stem), "fictional": key.get("fictional", False),
            "pages": result["meta"]["page_count"],
            "facts_extracted": len(facts), "matrix_rows": len(result["matrix"]),
            "requirement_rows": len(req_rows),
            "gonogo": {"score": result["gonogo"]["score"],
                       "recommendation": result["gonogo"]["recommendation"]},
            "commercial_fact_recall": round(fact_recall, 3),
            "requirement_recall": round(req_recall, 3),
            "matrix_precision_vs_key": round(precision, 3),
            "fact_detail": fact_detail, "requirement_detail": req_detail,
        })
        print(f"  facts recall {fact_recall:.2f} | req recall {req_recall:.2f} | "
              f"precision {precision:.2f} | score {result['gonogo']['score']}")

    out_json = os.path.join(ROOT, "outputs", "evaluation.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)

    lines = ["# TenderPilot Evaluation Report", "",
             "Measured against hand-built ground-truth keys for each document. "
             "Misses are listed, not hidden.", ""]
    lines.append("| Document | Pages | Fact recall | Requirement recall | Matrix precision vs key | Go/No-Go |")
    lines.append("|---|---|---|---|---|---|")
    for r in results:
        lines.append(f"| {r['doc']} | {r['pages']} | {r['commercial_fact_recall']:.0%} | "
                     f"{r['requirement_recall']:.0%} | {r['matrix_precision_vs_key']:.0%} | "
                     f"{r['gonogo']['score']} ({r['gonogo']['recommendation']}) |")
    for r in results:
        lines += ["", f"## {r['doc']}", ""]
        missed_f = [d for d in r["fact_detail"] if not d["found"]]
        lines.append(f"Commercial facts: {sum(d['found'] for d in r['fact_detail'])}/{len(r['fact_detail'])} found.")
        for d in missed_f:
            lines.append(f"- MISSED fact `{d['key']}` (expected: {d['expected']})")
        missed_r = [d for d in r["requirement_detail"] if not d["found"]]
        lines.append(f"Requirements: {sum(d['found'] for d in r['requirement_detail'])}/{len(r['requirement_detail'])} found.")
        for d in missed_r:
            lines.append(f"- MISSED requirement {d['id']}: {d['signature']}")
    with open(os.path.join(ROOT, "docs", "EVALUATION.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("Wrote", out_json, "and docs/EVALUATION.md")


if __name__ == "__main__":
    main()
