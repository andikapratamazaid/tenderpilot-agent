"""Stage 5b - Question Answering over the analysed document.

Strategy: route the question to structured facts first (exact answers with
page citations); fall back to sentence search scored by keyword overlap.
"""
import re

ROUTES = [
    (["bid bond", "bid security", "jaminan penawaran"], "bid_security"),
    (["deadline", "submit", "submission", "batas akhir", "batas waktu", "pemasukan"], "submission_deadline"),
    (["pre-bid", "prebid", "site visit", "aanwijzing", "penjelasan", "kunjungan lapangan"], "pre_bid_meeting"),
    (["validity", "valid", "masa berlaku"], "bid_validity"),
    (["performance security", "performance bond", "jaminan pelaksanaan"], "performance_security"),
    (["liquidated", "penalt", "denda"], "liquidated_damages"),
    (["payment", "paid", "pembayaran", "dibayar"], "payment_terms"),
    (["retention", "retensi"], "retention"),
    (["advance", "uang muka"], "advance_payment"),
    (["duration", "how long", "jangka waktu", "completion", "contract period"], "contract_duration"),
    (["defects", "pemeliharaan"], "defects_liability_period"),
    (["contract value", "estimated", "hps", "pagu", "worth", "budget"], "estimated_contract_value"),
    (["currency", "mata uang"], "currency"),
    (["volume", "wmt", "tonnage"], "production_volume"),
]

STOP = set("what is the a an of for in on to berapa apakah yang di ke dari dan atau ini itu "
           "how much many does do can i we you".split())


def answer(result, question):
    q = question.lower()
    facts = result["facts"]
    for keywords, ftype in ROUTES:
        if any(k in q for k in keywords):
            hits = [f for f in facts if f["type"] == ftype]
            if ftype == "liquidated_damages":
                hits += [f for f in facts if f["type"] == "ld_cap"]
            if hits:
                parts = [f"{h['value']} (page {h['page']}: \"{h['sentence'][:220]}\")" for h in hits]
                return {"answer": "; ".join(parts), "source": "structured_facts",
                        "pages": [h["page"] for h in hits]}
    # fallback: sentence search
    terms = [w for w in re.findall(r"[a-zA-Z]{3,}", q) if w not in STOP]
    best = []
    for s in result["_sentences"]:
        low = s["text"].lower()
        score = sum(1 for t in terms if t in low)
        if score:
            best.append((score, s))
    best.sort(key=lambda x: -x[0])
    if best:
        top = best[:2]
        parts = [f"(page {s['page']}: \"{s['text'][:220]}\")" for _, s in top]
        return {"answer": " ".join(parts), "source": "text_search",
                "pages": [s["page"] for _, s in top]}
    return {"answer": "No matching information was found in the extracted facts or document text.",
            "source": "none", "pages": []}
