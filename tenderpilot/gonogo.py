"""Stage 4 - Go/No-Go Assessment Agent.

Weighted score 0-100 from five components (approved design):
  data completeness 20 | security & penalty burden 25 | schedule realism 20
  experience burden 15 | payment terms 20
Recommendation: >=75 GO, 55-74 GO WITH NOTES, <55 NO-GO.
Every deduction is explained; the score is never a bare number.
"""
import re

CORE_FACTS = ["submission_deadline", "bid_security", "bid_validity", "performance_security",
              "liquidated_damages", "payment_terms", "contract_duration", "estimated_contract_value"]


def _num(text):
    m = re.search(r"([\d]+(?:[.,]\d+)?)", str(text))
    return float(m.group(1).replace(",", ".")) if m else None


def _by_type(facts):
    out = {}
    for f in facts:
        out.setdefault(f["type"], f)
    return out


def assess(facts, requirements, page_count):
    by = _by_type(facts)
    breakdown = {}
    flags = []

    # 1) Data completeness (20)
    found = [t for t in CORE_FACTS if t in by]
    breakdown["data_completeness"] = {"score": round(20 * len(found) / len(CORE_FACTS), 1),
                                      "max": 20,
                                      "notes": f"{len(found)}/{len(CORE_FACTS)} core commercial facts found: "
                                               + ", ".join(found)}
    for t in CORE_FACTS:
        if t not in by:
            flags.append({"flag": f"{t.replace('_', ' ').title()} not found in the document",
                          "reason": "A core commercial term could not be located by the extractor; verify manually before deciding.",
                          "page": None})

    # 2) Security & penalty burden (25)
    score = 25.0
    notes = []
    ps = _num(by.get("performance_security", {}).get("value", ""))
    if ps is not None and ps >= 10:
        score -= 5; notes.append(f"performance security {ps:g}% (-5)")
    bs = by.get("bid_security")
    if bs and bs.get("unit") == "percent":
        bsv = _num(bs["value"])
        if bsv and bsv > 3:
            score -= 5; notes.append(f"bid security {bsv:g}% > 3% (-5)")
    ld = _num(by.get("liquidated_damages", {}).get("value", ""))
    cap = _num(by.get("ld_cap", {}).get("value", ""))
    if ld is not None and ld > 0.1:
        score -= 5; notes.append(f"LD rate {ld:g}%/day above 0.1% (-5)")
    if cap is not None and cap > 10:
        score -= 4; notes.append(f"LD cap {cap:g}% above 10% (-4)")
    ret = _num(by.get("retention", {}).get("value", ""))
    if ret is not None and ret > 5:
        score -= 3; notes.append(f"retention {ret:g}% above 5% (-3)")
    if "advance_payment" in by and by["advance_payment"]["value"] == "none":
        score -= 2; notes.append("no advance payment (-2)")
    breakdown["security_penalty_burden"] = {"score": max(score, 0), "max": 25,
                                            "notes": "; ".join(notes) or "No heavy security/penalty burden detected."}
    if ld is not None and cap is not None and ld > 0.1 and cap > 10:
        flags.append({"flag": "Heavy liquidated damages exposure",
                      "reason": f"LD rate is {ld:g}% per day with a cap of {cap:g}% of contract value.",
                      "page": by["liquidated_damages"]["page"]})
    if ps is not None and ps >= 10:
        flags.append({"flag": "Performance security at or above 10%",
                      "reason": f"Performance security of {ps:g}% requires substantial bonding capacity.",
                      "page": by["performance_security"]["page"]})

    # 3) Schedule realism (20)
    score = 20.0
    notes = []
    dur = by.get("contract_duration")
    if dur:
        dv = _num(dur["value"])
        unit = dur["value"].lower()
        days = None
        if dv is not None:
            if "month" in unit or "bulan" in unit:
                days = dv * 30
            elif "year" in unit or "tahun" in unit:
                days = dv * 365
            else:
                days = dv
        if days is not None:
            if days < 180 and page_count > 50:
                score -= 8; notes.append(f"short duration (~{days:.0f} days) for a large document/scope (-8)")
            elif days < 90:
                score -= 6; notes.append(f"very short duration (~{days:.0f} days) (-6)")
            else:
                notes.append(f"duration ~{days:.0f} days appears workable")
    else:
        score = 8.0
        notes.append("contract duration not found; schedule cannot be validated (-12)")
    breakdown["schedule_realism"] = {"score": max(score, 0), "max": 20, "notes": "; ".join(notes)}

    # 4) Experience burden (15)
    strict = 0
    for r in requirements:
        low = r["requirement"].lower()
        if re.search(r"at least\s+(three|3|four|4|five|5|two|2)\s+\(?\d*\)?\s*(similar|projects|contracts)", low) or \
           re.search(r"at least\s+(ten|10|fifteen|15)\s+\(?\d*\)?\s*years", low) or \
           re.search(r"paling kurang\s+\d+\s*(proyek|pekerjaan sejenis)", low):
            strict += 1
    score = max(15 - 3 * strict, 3) if requirements else 8
    breakdown["experience_burden"] = {"score": score, "max": 15,
                                      "notes": f"{strict} strict experience/qualification thresholds detected "
                                               f"({'-3 each' if strict else 'none'})."}
    if strict >= 3:
        flags.append({"flag": "Multiple strict qualification thresholds",
                      "reason": f"{strict} demanding experience requirements were found; a single miss can disqualify the bid.",
                      "page": None})

    # 5) Payment terms (20)
    pay = _num(by.get("payment_terms", {}).get("value", ""))
    if pay is None:
        score = 8.0; pnotes = "payment period not found (-12)"
    elif pay <= 30:
        score = 20.0; pnotes = f"payment within {pay:g} days is favourable"
    elif pay <= 45:
        score = 16.0; pnotes = f"payment within {pay:g} days is acceptable"
    elif pay <= 60:
        score = 12.0; pnotes = f"payment within {pay:g} days requires working-capital planning"
    else:
        score = 7.0; pnotes = f"payment within {pay:g} days is slow (>60)"
        flags.append({"flag": "Slow payment terms",
                      "reason": f"Payment takes {pay:g} days, which strains subcontractor and supplier cash flow.",
                      "page": by["payment_terms"]["page"]})
    if ret is not None and ret > 5:
        score = max(score - 3, 0); pnotes += f"; retention {ret:g}% (-3)"
    breakdown["payment_terms"] = {"score": score, "max": 20, "notes": pnotes}

    total = round(sum(v["score"] for v in breakdown.values()), 1)
    recommendation = "GO" if total >= 75 else ("GO WITH NOTES" if total >= 55 else "NO-GO")
    flags = flags[:7]
    return {"score": total, "recommendation": recommendation, "breakdown": breakdown, "red_flags": flags}
