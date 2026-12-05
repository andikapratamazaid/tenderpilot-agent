"""Basic tests for the TenderPilot engine (run with pytest, project venv)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tenderpilot import parser as parser_mod          # noqa: E402
from tenderpilot import extractors, gonogo, qa as qa_mod  # noqa: E402
from tenderpilot.pipeline import analyze              # noqa: E402

SAMPLE1 = os.path.join(os.path.dirname(__file__), "..", "samples",
                       "sample_1_epc_office_building.pdf")
SAMPLE2 = os.path.join(os.path.dirname(__file__), "..", "samples",
                       "sample_2_mining_haulage_services.pdf")


def test_parser_pages_and_sentences():
    parsed = parser_mod.parse_pdf(SAMPLE1)
    assert parsed["page_count"] >= 35
    assert len(parsed["sentences"]) > 200
    assert all("page" in s and s["page"] >= 1 for s in parsed["sentences"])


def test_date_parsing():
    dates = extractors.find_dates("Submit on or before 27 February 2026 and 3 Maret 2026.")
    raws = [d[0] for d in dates]
    assert "27 February 2026" in raws
    assert any(d[1] == "2026-02-27" for d in dates)
    assert any(d[1] == "2026-03-03" for d in dates)


def test_sample1_core_facts():
    result = analyze(SAMPLE1)
    types = {f["type"] for f in result["facts"]}
    for expected in ("submission_deadline", "bid_security", "bid_validity",
                     "performance_security", "liquidated_damages", "payment_terms",
                     "contract_duration", "estimated_contract_value"):
        assert expected in types, f"missing {expected}"
    deadline = [f for f in result["facts"] if f["type"] == "submission_deadline"][0]
    assert deadline["unit"] == "2026-02-27"


def test_sample2_currency_and_volume():
    result = analyze(SAMPLE2)
    types = {f["type"] for f in result["facts"]}
    assert "production_volume" in types
    sec = [f for f in result["facts"] if f["type"] == "bid_security"]
    assert any("500,000,000" in f["value"] for f in sec)


def test_gonogo_bounds():
    result = analyze(SAMPLE1)
    g = result["gonogo"]
    assert 0 <= g["score"] <= 100
    assert g["recommendation"] in ("GO", "GO WITH NOTES", "NO-GO")
    assert len(g["red_flags"]) <= 7
    assert sum(c["max"] for c in g["breakdown"].values()) == 100


def test_qa_routes_to_facts():
    result = analyze(SAMPLE1)
    ans = qa_mod.answer(result, "What is the bid security?")
    assert ans["source"] == "structured_facts"
    assert "150,000" in ans["answer"]
    ans2 = qa_mod.answer(result, "When is the submission deadline?")
    assert "27 February 2026" in ans2["answer"]


def test_gonogo_empty_facts():
    g = gonogo.assess([], [], 10)
    assert g["score"] < 55  # nothing found -> cannot recommend GO
