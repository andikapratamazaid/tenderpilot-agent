"""TenderPilot Agent - Streamlit demo.

Run:  streamlit run app.py
Upload a tender PDF (ITB/RFQ), get the executive summary, key commercial
facts, the compliance matrix, the Go/No-Go assessment, and downloads.
"""
import os
import sys
import tempfile

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tenderpilot.pipeline import analyze          # noqa: E402
from tenderpilot import reporter, qa as qa_mod    # noqa: E402

st.set_page_config(page_title="TenderPilot Agent", layout="wide")
st.title("TenderPilot Agent")
st.caption("Multi-stage AI agent that reads EPC tender documents (ITB/RFQ PDFs) and produces an "
           "executive summary, a compliance matrix, a submission checklist, key dates and a "
           "Go/No-Go assessment. Rule-based offline engine - no API key required.")

uploaded = st.file_uploader("Upload a tender document (PDF)", type=["pdf"])

if uploaded is not None:
    with tempfile.TemporaryDirectory() as td:
        pdf_path = os.path.join(td, uploaded.name)
        with open(pdf_path, "wb") as fh:
            fh.write(uploaded.getbuffer())
        with st.spinner("Agents at work: reading, extracting, assessing..."):
            result = analyze(pdf_path)
            paths = reporter.save_all(result, td)
            files = {k: open(v, "rb").read() for k, v in paths.items()
                     if isinstance(v, str) and os.path.exists(v)}
        st.session_state["result"] = result
        st.session_state["files"] = files

result = st.session_state.get("result")
if result:
    g = result["gonogo"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pages", result["meta"]["page_count"])
    c2.metric("Commercial facts", len(result["facts"]))
    c3.metric("Matrix rows", len(result["matrix"]))
    c4.metric("Go/No-Go", f"{g['recommendation']} ({g['score']})")

    st.subheader("Executive summary")
    st.markdown(reporter.executive_summary(result))

    st.subheader("Compliance matrix (first 40 rows)")
    st.dataframe([{k: r[k] for k in ("requirement", "category", "mandatory", "value", "page", "risk")}
                  for r in result["matrix"][:40]], use_container_width=True)

    st.subheader("Ask the document")
    q = st.text_input("Question", placeholder="What is the bid security? / When is the submission deadline?")
    if q:
        ans = qa_mod.answer(result, q)
        st.write(ans["answer"])
        st.caption(f"Source: {ans['source']} | pages: {ans['pages']}")

    st.subheader("Downloads")
    files = st.session_state.get("files", {})
    labels = {"summary_md": "Executive summary (.md)", "matrix_xlsx": "Compliance matrix (.xlsx)",
              "checklist_md": "Submission checklist (.md)", "dates_ics": "Key dates (.ics)"}
    for key, label in labels.items():
        if key in files:
            st.download_button(label, files[key], file_name=f"tenderpilot_{key}")
else:
    st.info("Tip: try the fictional sample documents in the samples/ folder "
            "(sample_1_epc_office_building.pdf, sample_2_mining_haulage_services.pdf) "
            "or any real public tender PDF.")
