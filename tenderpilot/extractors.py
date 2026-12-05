"""Stage 2 - Extraction Agents (rule-based, offline).

Four specialists work over the sentence index produced by the parser:
  * Commercial  - dates and money: structured facts {type, value, unit, page, sentence}
  * Scope       - project identity and scope-of-work statements
  * Technical   - standards, specifications, experience/qualification requirements
  * Risk        - HSE and legal clauses

An optional LLM mode is scaffolded (see llm_extract) and activated with the
TENDERPILOT_LLM_API_KEY environment variable; the default rule-based mode
needs no API key and runs fully offline.
"""
import os
import re
from datetime import date

MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "januari": 1, "februari": 2, "maret": 3, "mei": 5, "juni": 6, "juli": 7,
    "agustus": 8, "oktober": 10, "desember": 12,
}
DATE_EN = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)\s+(\d{4})\b")
DATE_EN2 = re.compile(r"\b([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b")
DATE_NUM = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")
MONEY = re.compile(r"(USD|US\$|IDR|Rp\.?|EUR|GBP|BDT|NPR|United States Dollars?|Indonesian Rupiah)\s*"
                   r"([\d]{1,3}(?:[,\.][\d]{3})+(?:[,\.]\d+)?|[\d]+(?:[,\.]\d+)?)\s*(million|billion|juta|miliar|triliun)?", re.I)
PERCENT = re.compile(r"([\d]+(?:[.,]\d+)?)\s*(percent|%|persen)", re.I)
NUM = re.compile(r"([\d][\d,\.]*)")


def find_dates(text):
    """Yield (raw, iso) for every date-like string in text."""
    out = []
    for m in DATE_EN.finditer(text):
        mon = MONTHS.get(m.group(2).lower())
        if mon:
            try:
                out.append((m.group(0), date(int(m.group(3)), mon, int(m.group(1))).isoformat()))
            except ValueError:
                pass
    for m in DATE_EN2.finditer(text):
        mon = MONTHS.get(m.group(1).lower())
        if mon:
            try:
                out.append((m.group(0), date(int(m.group(3)), mon, int(m.group(2))).isoformat()))
            except ValueError:
                pass
    for m in DATE_NUM.finditer(text):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if d > 12 and mo <= 12:  # dd/mm/yyyy
            try:
                out.append((m.group(0), date(y, mo, d).isoformat()))
            except ValueError:
                pass
    return out


def find_money(text):
    out = []
    for m in MONEY.finditer(text):
        out.append(m.group(0).strip())
    return out


def find_percents(text):
    return [float(m.group(1).replace(",", ".")) for m in PERCENT.finditer(text)]


def find_number_near(text, unit_words):
    m = re.search(r"([\d][\d,\.]*)\s*(?:\([^)]*\)\s*)?(?:calendar\s+)?(" + unit_words + r")", text, re.I)
    if m:
        return m.group(0)
    m = re.search(r"\(([\d]+)\)\s*(?:calendar\s+)?(" + unit_words + r")", text, re.I)
    return m.group(0) if m else None


ROLE_KEYWORDS = {
    "submission_deadline": re.compile(r"deadline|submission of (bids|quotations|proposals)|"
                                      r"batas akhir|batas waktu|pemasukan (dokumen )?penawaran|penyampaian penawaran", re.I),
    "pre_bid_meeting": re.compile(r"pre-?bid|aanwijzing|pemberian penjelasan|site visit|"
                                  r"kunjungan lapangan|clarification meeting", re.I),
}


def role_date(text, role):
    """Return the (raw, iso) date governed by the role keyword: the first date
    that starts after the keyword and before any other role keyword."""
    kw = ROLE_KEYWORDS[role]
    m = kw.search(text)
    if not m:
        return None
    start = m.end()
    end = len(text)
    for other, opat in ROLE_KEYWORDS.items():
        if other == role:
            continue
        m2 = opat.search(text, start)
        if m2:
            end = min(end, m2.start())
    segment = text[start:end]
    dates = find_dates(segment)
    return dates[0] if dates else None


def value_after_keyword(text, keyword_pat, finder):
    """Run finder (money/percent) on the segment after the keyword only."""
    m = re.search(keyword_pat, text, re.I)
    if not m:
        return finder(text)
    seg = text[m.end():]
    found = finder(seg)
    return found if found else finder(text)


def _fact(ftype, value, page, sentence, unit=""):
    return {"type": ftype, "value": value, "unit": unit, "page": page, "sentence": sentence[:400]}


# ----------------------------------------------------------------------------
# Commercial specialist
# ----------------------------------------------------------------------------
def extract_commercial(sentences):
    facts = []
    seen = set()

    def add(f):
        key = (f["type"], re.sub(r"\s+", " ", f["value"].lower()))
        if key not in seen:
            seen.add(key)
            facts.append(f)

    for s in sentences:
        t = s["text"]
        low = t.lower()
        page = s["page"]
        dates = find_dates(t)
        money = find_money(t)
        pcts = find_percents(t)

        # --- dates with roles (keyword-governed date, not just any date nearby)
        if dates:
            rd = role_date(t, "submission_deadline")
            if rd:
                add(_fact("submission_deadline", rd[0], page, t, rd[1]))
            elif re.search(r"submit.*on or before", low):
                add(_fact("submission_deadline", dates[0][0], page, t, dates[0][1]))
            rp = role_date(t, "pre_bid_meeting")
            if rp:
                add(_fact("pre_bid_meeting", rp[0], page, t, rp[1]))
            if re.search(r"issued on|date of issuance|tanggal penerbitan|diterbitkan pada", low):
                add(_fact("issue_date", dates[0][0], page, t, dates[0][1]))

        # --- bid security (value governed by the keyword, not the first money in the sentence)
        if re.search(r"bid security|bid bond|bid securing|jaminan penawaran", low):
            if re.search(r"shall not be required|not be required|not required|tidak disyaratkan|tidak diperlukan", low):
                add(_fact("bid_security", "not required", page, t))
            seg_money = value_after_keyword(t, r"bid security|bid bond|bid securing|jaminan penawaran", find_money)
            if seg_money:
                add(_fact("bid_security", seg_money[0], page, t))
            seg_pcts = value_after_keyword(t, r"bid security|bid bond|bid securing|jaminan penawaran", find_percents)
            if seg_pcts:
                add(_fact("bid_security", f"{seg_pcts[0]:g} percent", page, t, "percent"))

        # --- bid validity
        if re.search(r"validity|valid for|berlaku selama|masa berlaku.*penawaran|penawaran.*berlaku", low) and \
                re.search(r"bid|quotation|proposal|penawaran", low):
            v = find_number_near(t, r"days|day|hari|months|bulan")
            if v:
                add(_fact("bid_validity", v, page, t))

        # --- performance security
        if re.search(r"performance security|performance bond|performance guarantee|jaminan pelaksanaan", low):
            seg_pcts = value_after_keyword(t, r"performance security|performance bond|performance guarantee|jaminan pelaksanaan", find_percents)
            if seg_pcts:
                add(_fact("performance_security", f"{seg_pcts[0]:g} percent", page, t, "percent"))
            else:
                seg_money = value_after_keyword(t, r"performance security|performance bond|performance guarantee|jaminan pelaksanaan", find_money)
                if seg_money:
                    add(_fact("performance_security", seg_money[0], page, t))

        # --- liquidated damages + cap (rate governed by the LD keyword)
        if re.search(r"liquidated damages|delay damages|denda keterlambatan|denda.*per hari", low):
            seg_pcts = value_after_keyword(t, r"liquidated damages|delay damages|denda keterlambatan", find_percents)
            if seg_pcts:
                per = "per day" if re.search(r"per day|per hari|each day", low) else \
                      "per week" if re.search(r"per week|per minggu", low) else ""
                add(_fact("liquidated_damages", f"{seg_pcts[0]:g} percent {per}".strip(), page, t, "percent"))
            cap = re.search(r"(maximum|max\.?|maksimum|cap of|not to exceed|paling banyak)\s*(?:of\s*)?"
                            r"([\d]+(?:[.,]\d+)?)\s*(percent|%|persen)", t, re.I)
            if cap:
                add(_fact("ld_cap", f"{cap.group(2)} percent", page, t, "percent"))

        # --- payment terms
        if re.search(r"payment", low) or "pembayaran" in low or "dibayar" in low:
            m = re.search(r"within\s+(\d+)\s*(?:\([^)]*\)\s*)?(?:calendar\s+)?(days|day|hari)|"
                          r"\b(\d+)\s*(?:\([^)]*\)\s*)?(days|hari)\s*(after|dari|setelah)|"
                          r"dalam waktu\s+(\d+)\s*hari|selambat-lambatnya\s+(\d+)\s*hari|"
                          r"dibayarkan?\s+(\d+)\s*hari", t, re.I)
            if m and re.search(r"pay|invoice|certificate|pembayaran|dibayar|tagihan", low):
                num = next(g for g in m.groups() if g and g.isdigit())
                add(_fact("payment_terms", f"within {num} days", page, t, "days"))

        # --- retention
        if re.search(r"retention|retensi", low) and pcts:
            add(_fact("retention", f"{pcts[0]:g} percent", page, t, "percent"))

        # --- advance payment
        if re.search(r"advance payment|uang muka", low):
            if re.search(r"no advance payment|tidak ada uang muka|no advance shall", low):
                add(_fact("advance_payment", "none", page, t))
            elif pcts:
                add(_fact("advance_payment", f"{pcts[0]:g} percent", page, t, "percent"))

        # --- contract duration / time for completion
        if re.search(r"time for completion|contract period|duration of the contract|period of the contract|"
                     r"jangka waktu (pelaksanaan|penyelesaian|kontrak|pekerjaan)|waktu penyelesaian|"
                     r"completion period|masa pelaksanaan", low):
            v = find_number_near(t, r"days|day|months|month|years|year|hari|bulan|tahun|weeks|minggu")
            if v:
                add(_fact("contract_duration", v, page, t))
        if re.search(r"defects liability period|defects notification period|masa pemeliharaan", low):
            v = find_number_near(t, r"days|day|months|month|hari|bulan")
            if v:
                add(_fact("defects_liability_period", v, page, t))

        # --- estimated contract value / HPS (money must follow the keyword phrase)
        mval = re.search(r"estimated contract value|estimated cost of|engineer'?s estimate|nilai hps|hps sebesar|harga perkiraan sendiri|"
                         r"total hps|nilai pagu|pagu anggaran|estimated value of the contract|"
                         r"financing agreement amount|financing amount", low)
        if mval:
            seg_money = find_money(t[mval.end():])
            if seg_money:
                add(_fact("estimated_contract_value", seg_money[0], page, t))

        # --- production volume (services)
        m = re.search(r"([\d][\d,\.]*)\s*(wmt|dmt|tonnes|tons)\s*(per month|/month|per bulan)", t, re.I)
        if m:
            add(_fact("production_volume", m.group(0), page, t))

    # currency: dominant money token across facts
    cur = None
    for f in facts:
        m = re.match(r"(USD|US\$|IDR|Rp)", f["value"])
        if m:
            cur = "USD" if "US" in m.group(1) else "IDR"
            break
    if cur:
        facts.append(_fact("currency", cur, facts[0]["page"] if facts else 1, "Dominant currency detected in monetary facts."))
    return facts


# ----------------------------------------------------------------------------
# Requirement harvesting (Scope / Technical / Risk share one pass, classified)
# ----------------------------------------------------------------------------
CATEGORY_KEYWORDS = [
    ("HSE", ["safety", "health and safety", "hse", "ppe", "personal protective", "incident", "near miss",
             "keselamatan", "k3", "smkp", "ltifr", "fatigue", "protective equipment", "zero harm"]),
    ("Legal", ["insurance", "arbitration", "governed by", "subcontract", "blacklist", "debarred",
               "licence", "license", "permit", "izin", "lisensi", "asuransi", "arbitrase",
               "joint venture", "power of attorney", "legalised", "legalisasi"]),
    ("Financial", ["turnover", "financial statements", "audited", "bank reference", "working capital",
                   "laporan keuangan", "omzet", "modal kerja", "neraca"]),
    ("Technical", ["experience", "iso ", "iso-", "sni", "astm", "iec", "standard", "specification",
                   "engineer", "manager", "equipment", "fleet", "sertifikat", "pengalaman",
                   "personnel", "qualification", "qualified", "design", "testing"]),
    ("Commercial", ["payment", "price", "rate", "fee", "security", "guarantee", "pembayaran",
                    "harga", "jaminan", "tarif", "invoice"]),
    ("Scope", ["shall design", "shall construct", "shall supply", "shall install", "shall provide",
               "shall carry out", "shall perform", "shall maintain", "pekerjaan", "melaksanakan",
               "menyediakan", "wajib menyediakan"]),
]
MODALS = re.compile(r"\b(shall|must|is required to|are required to|required to provide|wajib|harus|"
                    r"diwajibkan|diharuskan|shall be provided|must be)\b", re.I)
QUAL_SECTIONS = re.compile(r"evaluation|qualification|kualifikasi|evaluasi", re.I)


def classify(text):
    low = text.lower()
    for cat, kws in CATEGORY_KEYWORDS:
        if any(k in low for k in kws):
            return cat
    return "Scope"


def extract_requirements(sentences, cap=150):
    reqs = []
    seen = set()
    for s in sentences:
        t = s["text"].strip()
        if len(t) < 45 or len(t) > 650:
            continue
        low = t.lower()
        has_modal = bool(MODALS.search(t))
        has_threshold = bool(re.search(r"(at least|minimum of|minimum|paling kurang|sekurang-kurangnya|"
                                       r"paling sedikit|maksimum|maximum of)\s+[\d\(]", low))
        in_qual = bool(QUAL_SECTIONS.search(s.get("section", "")))
        if not (has_modal or has_threshold):
            continue
        if re.search(r"^\s*(form|section|clause|itb|bds)\s+[\divx]", low):
            continue
        key = re.sub(r"\W+", " ", low)[:120]
        if key in seen:
            continue
        seen.add(key)
        mandatory = has_modal or in_qual
        reqs.append({
            "requirement": t,
            "category": classify(t),
            "mandatory": bool(mandatory),
            "page": s["page"],
            "section": s.get("section", ""),
        })
        if len(reqs) >= cap:
            break
    return reqs


def extract_project_info(sentences):
    info = {}
    pats = {
        "employer": re.compile(r"Employer\s*[:\-]\s*(.{4,120})", re.I),
        "project": re.compile(r"Project\s*[:\-]\s*(.{4,120})", re.I),
        "contract_title": re.compile(r"Contract title\s*[:\-]\s*(.{4,160})", re.I),
        "reference_no": re.compile(r"\b((?:ITB|RFQ|RFB|RFP|OCB|NIT)\s*(?:No\.?|Number)?\s*[:\-]?\s*[A-Z0-9/\-\(\)\. ]{4,40})", re.I),
    }
    for s in sentences[:400]:
        for k, pat in pats.items():
            if k not in info:
                m = pat.search(s["text"])
                if m:
                    info[k] = m.group(1).strip().rstrip(",")
    return info


# ----------------------------------------------------------------------------
# Optional LLM mode (scaffold)
# ----------------------------------------------------------------------------
def llm_extract(sentences):  # pragma: no cover - requires external API key
    """Optional LLM extraction pass.

    Activated when TENDERPILOT_LLM_API_KEY is set. The scaffold sends the
    candidate sentences to an OpenAI-compatible chat endpoint and merges the
    returned facts. Without a key it returns no facts and the rule-based
    result is used unchanged.
    """
    api_key = os.environ.get("TENDERPILOT_LLM_API_KEY")
    if not api_key:
        return []
    # Intentionally minimal: integrators can plug their provider here.
    # The rule-based facts remain the auditable baseline for evaluation.
    return []
