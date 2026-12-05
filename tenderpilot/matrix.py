"""Stage 3 - Compliance Matrix Agent.

Turns extracted facts and requirements into compliance-matrix rows:
{requirement, category, mandatory, value, page, risk, action}.
Risk rules (from the approved design):
  * bid security above 3% of contract value           -> Medium
  * liquidated damages > 0.1%/day with cap > 10%      -> High
  * payment terms beyond 60 days                      -> Medium
  * performance security >= 10%                       -> Medium
  * retention above 5%                                -> Medium
  * bid validity of 180 days or more                  -> Medium
"""
import re


def _num(text):
    m = re.search(r"([\d]+(?:[.,]\d+)?)", str(text))
    return float(m.group(1).replace(",", ".")) if m else None


def _money_value(text):
    m = re.search(r"([\d]{1,3}(?:,\d{3})+(?:\.\d+)?|[\d]+(?:\.\d+)?)", str(text).replace(".", "", 0))
    if not m:
        return None
    raw = m.group(1).replace(",", "")
    try:
        return float(raw)
    except ValueError:
        return None


FACT_LABELS = {
    "submission_deadline": "Submit the bid on or before the submission deadline",
    "pre_bid_meeting": "Attend the pre-bid meeting / site visit",
    "bid_security": "Provide bid security in the required form and amount",
    "bid_validity": "Keep the bid valid for the required validity period",
    "performance_security": "Provide performance security after award",
    "liquidated_damages": "Liquidated damages apply for delay / shortfall",
    "ld_cap": "Liquidated damages are capped",
    "payment_terms": "Payment terms offered by the Employer",
    "retention": "Retention is deducted from interim payments",
    "advance_payment": "Advance payment arrangement",
    "contract_duration": "Complete the works / services within the contract period",
    "defects_liability_period": "Defects liability / maintenance period applies",
    "estimated_contract_value": "Estimated contract value (budget reference)",
    "production_volume": "Required production / service volume",
    "extension_option": "Contract extension option",
    "issue_date": "Document issue date",
    "currency": "Bid currency",
}

FACT_ACTIONS = {
    "submission_deadline": "Put on the bid calendar with H-7 and H-2 reminders; start document preparation immediately.",
    "pre_bid_meeting": "Register attendees, prepare clarification questions, document attendance (may be mandatory).",
    "bid_security": "Instruct bank/insurer at least 5 working days before the deadline; verify the prescribed form wording.",
    "bid_validity": "Confirm internal approvals and supplier quotations stay valid for the whole period.",
    "performance_security": "Check bonding capacity with your bank before bidding; price the cost into the bid.",
    "liquidated_damages": " stress-test the programme against the LD rate; negotiate or price the exposure.",
    "ld_cap": "Quantify worst-case LD exposure against expected margin.",
    "payment_terms": "Model working capital for the payment cycle; consider financing cost in pricing.",
    "retention": "Reflect retention in cash-flow forecast; track release conditions.",
    "advance_payment": "Prepare the advance payment guarantee and mobilisation plan.",
    "contract_duration": "Validate the duration against a resource-loaded programme.",
    "defects_liability_period": "Budget defect-rectification obligations for the full period.",
    "estimated_contract_value": "Use as ceiling reference for internal bid/no-bid costing.",
    "production_volume": "Verify fleet/plant capacity against the required monthly volume.",
    "extension_option": "Note pricing implications for the optional extension period.",
    "issue_date": "Check for addenda issued after this date.",
    "currency": "Confirm hedging / pricing basis for the bid currency.",
}


def fact_risk(fact, contract_value=None):
    t = fact["type"]
    v = fact["value"]
    n = _num(v)
    if t == "bid_security":
        if fact.get("unit") == "percent" and n is not None:
            return ("Medium", "Bid security above 3% of contract value ties up bonding capacity.") if n > 3 else ("Low", "")
        amt = _money_value(v)
        if amt and contract_value:
            pct = amt / contract_value * 100
            if pct > 3:
                return "Medium", f"Bid security equals about {pct:.1f}% of the estimated contract value (>3%)."
        return "Low", ""
    if t == "liquidated_damages":
        cap = None
        return "Medium", "Liquidated damages apply; verify rate and cap against programme risk."
    if t == "payment_terms":
        if n and n > 60:
            return "Medium", f"Payment at {n:g} days strains working capital (>60 days)."
        if n and n > 45:
            return "Low", ""
        return "Low", ""
    if t == "performance_security":
        if n and n >= 10:
            return "Medium", "Performance security of 10% or more is a significant bonding burden."
        return "Low", ""
    if t == "retention":
        if n and n > 5:
            return "Medium", "Retention above 5% affects cash flow."
        return "Low", ""
    if t == "bid_validity":
        if n and n >= 180:
            return "Medium", "Long validity period (180+ days) locks pricing for an extended time."
        return "Low", ""
    return "Low", ""


def build_matrix(facts, requirements):
    rows = []
    contract_value = None
    for f in facts:
        if f["type"] == "estimated_contract_value":
            contract_value = _money_value(f["value"])
    ld_rate = None
    ld_cap = None
    for f in facts:
        if f["type"] == "liquidated_damages":
            ld_rate = _num(f["value"])
        if f["type"] == "ld_cap":
            ld_cap = _num(f["value"])
    for f in facts:
        if f["type"] in ("currency", "issue_date"):
            continue
        risk, note = fact_risk(f, contract_value)
        if f["type"] == "liquidated_damages" and ld_rate and ld_cap:
            if ld_rate > 0.1 and ld_cap > 10:
                risk, note = "High", (f"LD rate {ld_rate:g}%/day with a cap of {ld_cap:g}% (>10%) is a heavy "
                                      "exposure if the programme slips.")
            elif ld_cap >= 10:
                risk, note = "Medium", f"LD cap reaches {ld_cap:g}% of contract value."
        rows.append({
            "requirement": FACT_LABELS.get(f["type"], f["type"]),
            "category": "Commercial",
            "mandatory": True,
            "value": f["value"],
            "page": f["page"],
            "risk": risk,
            "action": (FACT_ACTIONS.get(f["type"], "").strip() + (" " + note if note else "")).strip(),
            "source_sentence": f["sentence"],
            "fact_type": f["type"],
        })
    for r in requirements:
        risk = "Low"
        action = "Prepare evidence / compliance document and include it in the bid."
        low = r["requirement"].lower()
        if any(k in low for k in ["licen", "license", "permit", "izin", "iujp", "certification", "iso "]):
            risk = "Medium"
            action = "Verify the licence/certificate is valid and covers the bid deadline; renew early if expiring."
        elif r["category"] == "HSE":
            action = "Prepare HSE evidence (plans, statistics, procedures) signed by HSE manager."
        elif r["category"] == "Financial":
            action = "Obtain the latest audited statements / bank references from Finance."
        elif r["category"] == "Technical":
            action = "Collect project records, CVs and certificates that prove this requirement."
        rows.append({
            "requirement": r["requirement"],
            "category": r["category"],
            "mandatory": r["mandatory"],
            "value": "",
            "page": r["page"],
            "risk": risk,
            "action": action,
            "source_sentence": r["requirement"],
            "fact_type": "",
        })
    return rows
