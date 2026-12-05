"""Stage 1 - Document Reader Agent.

Parses a tender PDF with PyMuPDF into a structured representation:
per-page text and tables, detected sections, and a flat sentence index
where every sentence keeps its page number (the basis for citations).
"""
import re

import pymupdf

SECTION_PATTERNS = [
    re.compile(r"^\s*(SECTION|Section|PART|Part|BAB|Chapter|CHAPTER)\s+([IVXLC\d]+)\s*[-–—:.]?\s*(.{3,90})$"),
    re.compile(r"^\s*(INSTRUCTIONS TO BIDDERS|BID DATA SHEET|EVALUATION AND QUALIFICATION CRITERIA|"
               r"SCOPE OF WORKS|SCOPE OF SERVICES|TECHNICAL SPECIFICATIONS|GENERAL CONDITIONS OF CONTRACT|"
               r"KEY CONTRACT TERMS|BIDDING FORMS|QUOTATION FORMS|INSTRUKSI KEPADA PESERTA|"
               r"LEMBAR DATA PEMILIHAN|LEMBAR DATA KUALIFIKASI|SYARAT-SYARAT UMUM KONTRAK|"
               r"SYARAT-SYARAT KHUSUS KONTRAK|SPESIFIKASI TEKNIS|SPESIFIKASI UMUM)\s*$", re.I),
]


def _clean(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_sentences(text: str):
    """Split page text into sentences, tolerant of tender-document formatting."""
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)
    # Protect common abbreviations and decimal numbers
    text = text.replace("No.", "No\u0001").replace("Nos.", "Nos\u0001")
    parts = re.split(r"(?<=[.;])\s+(?=[A-Z0-9\"“(])", text)
    out = []
    for p in parts:
        p = p.replace("\u0001", ".").strip()
        if len(p) >= 3:
            out.append(p)
    return out


def parse_pdf(path: str) -> dict:
    doc = pymupdf.open(path)
    pages = []
    sentences = []
    sections = []
    current_section = "Front Matter"
    for i, page in enumerate(doc):
        pno = i + 1
        raw = page.get_text()
        text = _clean(raw)
        tables = []
        try:
            for tab in page.find_tables():
                rows = []
                for row in tab.extract():
                    rows.append([_clean(c) if c else "" for c in row])
                if rows:
                    tables.append(rows)
        except Exception:
            pass
        # Section detection on raw lines
        for line in raw.split("\n"):
            line_s = line.strip()
            for pat in SECTION_PATTERNS:
                m = pat.match(line_s)
                if m:
                    title = line_s[:110]
                    if not sections or sections[-1]["title"] != title:
                        sections.append({"title": title, "start_page": pno})
                        current_section = title
                    break
        for s in split_sentences(raw):
            sentences.append({"text": s, "page": pno, "section": current_section})
        # Table rows as separate units: keeps Bid Data Sheet rows intact
        # (flowing page text merges neighbouring rows into mega-sentences).
        for tab in tables:
            for row in tab:
                cells = [c for c in row if c]
                if len(cells) >= 2:
                    joined = " | ".join(cells)
                    if len(joined) >= 8:
                        sentences.append({"text": joined, "page": pno,
                                          "section": current_section + " (table)"})
        pages.append({"page": pno, "text": text, "tables": tables})
    return {
        "file": path,
        "page_count": doc.page_count,
        "pages": pages,
        "sentences": sentences,
        "sections": sections,
    }
