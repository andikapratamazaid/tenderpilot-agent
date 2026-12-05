#!/usr/bin/env python3
"""Generate the two fictional sample tender documents (clearly labelled SAMPLE)
with planted, machine-checkable facts, plus their ground-truth key files.

Run with the project venv:  .venv/bin/python scripts/generate_samples.py
"""
import json
import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, PageBreak)
from reportlab.lib import colors

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "..", "samples")

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=16, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, spaceBefore=10, spaceAfter=5)
H3 = ParagraphStyle("H3", parent=styles["Heading3"], fontSize=11.5, spaceBefore=8, spaceAfter=4)
BODY = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=10.5, leading=14.5, spaceAfter=5)
TITLE = ParagraphStyle("Title2", parent=styles["Title"], fontSize=21, leading=26)
CENTER = ParagraphStyle("Center", parent=BODY, alignment=1)
WARN = ParagraphStyle("Warn", parent=BODY, textColor=colors.HexColor("#B00000"),
                      fontName="Helvetica-Bold", alignment=1, fontSize=11.5)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(15 * mm, 10 * mm, "SAMPLE DOCUMENT - FICTIONAL - FOR SOFTWARE DEMONSTRATION ONLY")
    canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(path, story):
    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                          topMargin=16 * mm, bottomMargin=16 * mm,
                          title=os.path.basename(path), author="TenderPilot sample generator")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=footer)])
    doc.build(story)


def bds_table(rows):
    data = [[Paragraph(f"<b>{a}</b>", BODY), Paragraph(b, BODY)] for a, b in rows]
    t = Table(data, colWidths=[52 * mm, 118 * mm])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F2F2F2")),
    ]))
    return t


def filler_clauses(prefix, topics, count, start=1):
    """Generate plausible generic clauses to give the document realistic bulk."""
    out = []
    for i in range(count):
        topic = topics[i % len(topics)]
        out.append(Paragraph(
            f"{prefix}.{start + i} The Contractor shall comply with the requirements regarding "
            f"{topic}. All works, materials and services related to {topic} shall be executed in "
            f"accordance with the applicable codes and standards referenced in this Section and "
            f"shall be subject to inspection and approval by the Engineer. The Contractor shall "
            f"submit, within fourteen (14) days after the Effective Date, a detailed method "
            f"statement describing how compliance with this clause will be achieved, and shall "
            f"not commence the affected part of the Works until the method statement has been "
            f"approved. Any non-conformance identified during inspection shall be rectified by "
            f"the Contractor at its own cost within the period instructed by the Engineer.", BODY))
    return out


# ----------------------------------------------------------------------------
# DOCUMENT A - EPC office building (fictional)
# ----------------------------------------------------------------------------
def doc_a():
    S = []
    S.append(Paragraph("SAMPLE DOCUMENT - FICTIONAL", WARN))
    S.append(Spacer(1, 6 * mm))
    S.append(Paragraph("INVITATION TO BID", TITLE))
    S.append(Paragraph("Design and Construction of a 12-Storey Office Building<br/>on an EPC / Turnkey Basis", CENTER))
    S.append(Spacer(1, 4 * mm))
    S.append(Paragraph("Employer: PT Nusantara Property Development (a fictional company)", CENTER))
    S.append(Paragraph("Project: Graha Nusantara Office Tower, Jakarta, Indonesia (fictional)", CENTER))
    S.append(Paragraph("ITB No.: ITB/EPC/2026/014", CENTER))
    S.append(Paragraph("Issued on: 12 January 2026", CENTER))
    S.append(PageBreak())

    S.append(Paragraph("SECTION I - INSTRUCTIONS TO BIDDERS", H1))
    S.append(Paragraph(
        "1.1 The Employer, PT Nusantara Property Development, invites sealed Bids from eligible "
        "Bidders for the design and construction of a 12-storey office building including "
        "basement parking, mechanical and electrical installations, and external works, on an "
        "engineering, procurement and construction (EPC) turnkey basis (the \"Works\").", BODY))
    S.append(Paragraph(
        "1.2 The estimated contract value for the Works is USD 7,500,000 (seven million five "
        "hundred thousand United States Dollars), excluding value added tax.", BODY))
    S.append(Paragraph(
        "1.3 Bidders must submit their Bids on or before the deadline stated in the Bid Data "
        "Sheet. Late Bids will be rejected and returned unopened.", BODY))
    S.append(Paragraph(
        "1.4 A pre-bid meeting will be held on 28 January 2026 at 10:00 hours at the Employer's "
        "office in Jakarta. Attendance is optional but strongly recommended.", BODY))
    S.append(Paragraph(
        "1.5 Each Bid must be accompanied by a Bid Security in the amount stated in the Bid "
        "Data Sheet, in the form of an unconditional bank guarantee issued by a reputable bank.", BODY))
    S.append(Paragraph(
        "1.6 Bids shall remain valid for the period stated in the Bid Data Sheet. A Bid valid "
        "for a shorter period may be rejected as non-responsive.", BODY))
    S += filler_clauses("1", ["site information and investigations", "language and law",
                              "communications and notices", "assignment and subcontracting limits",
                              "documents forming the contract", "interpretation of the bidding documents"], 18, start=7)
    S.append(PageBreak())

    S.append(Paragraph("SECTION II - BID DATA SHEET", H1))
    S.append(bds_table([
        ("ITB Clause 1.2 - Estimated Contract Value", "USD 7,500,000 (excluding VAT)"),
        ("ITB Clause 1.3 - Deadline for Submission of Bids", "27 February 2026 at 14:00 hours (Jakarta time)"),
        ("ITB Clause 1.4 - Pre-Bid Meeting", "28 January 2026 at 10:00 hours, Employer's office, Jakarta"),
        ("ITB Clause 1.5 - Bid Security", "USD 150,000 (one hundred fifty thousand United States Dollars), equivalent to 2 percent of the estimated contract value"),
        ("ITB Clause 1.6 - Bid Validity Period", "120 (one hundred twenty) calendar days from the deadline for submission of Bids"),
        ("Currency of Bid", "United States Dollar (USD)"),
        ("Language of Bid", "English"),
        ("Number of Copies", "One (1) original and two (2) copies, plus one (1) electronic copy on USB drive"),
    ]))
    S.append(PageBreak())

    S.append(Paragraph("SECTION III - EVALUATION AND QUALIFICATION CRITERIA", H1))
    reqs_a_eval = [
        "The Bidder must have completed at least two (2) similar EPC building projects, each with a minimum contract value of USD 5,000,000, during the last seven (7) years.",
        "The Bidder must demonstrate an average annual turnover of at least USD 10,000,000 over the last three (3) financial years.",
        "The Bidder must provide audited financial statements for the last three (3) years.",
        "The Bidder shall appoint a Project Manager with at least ten (10) years of experience in building construction, of which at least five (5) years in a project management role.",
        "The Bidder shall appoint a Design Manager who is a licensed professional engineer with at least eight (8) years of design experience.",
        "The Bidder must hold a valid ISO 9001:2015 quality management certification.",
        "The Bidder must not have been blacklisted or debarred by any government agency during the last five (5) years and shall submit a signed declaration to that effect.",
        "Joint ventures are permitted with a maximum of three (3) members; the lead member must hold at least fifty (50) percent participation.",
    ]
    for i, r in enumerate(reqs_a_eval):
        S.append(Paragraph(f"3.{i + 1} {r}", BODY))
    S.append(PageBreak())

    S.append(Paragraph("SECTION IV - SCOPE OF WORKS", H1))
    S.append(Paragraph(
        "4.1 The Contractor shall design, procure, construct, test and commission the complete "
        "Works, including but not limited to: architectural and structural design; two (2) "
        "basement levels for parking; twelve (12) above-ground office floors; facade and "
        "curtain wall systems; elevators and escalators; HVAC installations; electrical and "
        "ICT installations; plumbing and fire protection systems; interior fit-out of common "
        "areas; and external works including roads, drainage and landscaping.", BODY))
    reqs_a_scope = [
        "The Contractor shall carry out a geotechnical investigation of the Site before commencing detailed design.",
        "The Contractor shall obtain all construction permits required under Indonesian law at its own cost, except the building permit (PBG) which is provided by the Employer.",
        "The Contractor shall provide a construction programme in Primavera P6 or Microsoft Project format within twenty-one (21) days after the Effective Date.",
        "The Contractor shall employ a full-time Safety Officer on Site throughout the construction period.",
    ]
    for i, r in enumerate(reqs_a_scope):
        S.append(Paragraph(f"4.{i + 2} {r}", BODY))
    S += filler_clauses("4", ["earthworks and foundations", "concrete works", "structural steel works",
                              "masonry and plastering", "roofing and waterproofing", "doors and windows",
                              "floor and wall finishes", "painting works", "sanitary installations",
                              "electrical installations", "lighting systems", "fire alarm systems",
                              "elevator installation", "external drainage", "roadworks and paving",
                              "landscaping works"], 66, start=6)
    S.append(PageBreak())

    S.append(Paragraph("SECTION V - TECHNICAL SPECIFICATIONS", H1))
    reqs_a_tech = [
        "All structural concrete shall have a minimum compressive strength of 35 MPa at twenty-eight (28) days and shall comply with SNI 2847:2019.",
        "Reinforcing steel shall comply with SNI 2052:2017 and ASTM A615 standards.",
        "The building shall be designed for seismic loads in accordance with SNI 1726:2019.",
        "All electrical installations shall comply with IEC 60364 and the Indonesian PUIL 2020 requirements.",
        "The Contractor shall provide a building management system (BMS) covering HVAC, lighting and energy monitoring for all floors.",
        "Glass for the curtain wall shall be double-glazed low-e glass with a maximum U-value of 1.8 W/m2K.",
    ]
    for i, r in enumerate(reqs_a_tech):
        S.append(Paragraph(f"5.{i + 1} {r}", BODY))
    S += filler_clauses("5", ["cement and aggregates", "formwork systems", "structural connections",
                              "curtain wall aluminium profiles", "HVAC chillers and AHUs", "piping materials",
                              "cable trays and conduits", "switchgear and panels", "sanitary fixtures",
                              "fire pumps and sprinklers", "generator sets", "lightning protection"], 70, start=7)
    S.append(PageBreak())

    S.append(Paragraph("SECTION VI - GENERAL CONDITIONS OF CONTRACT (SUMMARY OF KEY TERMS)", H1))
    S.append(Paragraph(
        "6.1 The Time for Completion of the Works shall be 540 (five hundred forty) calendar "
        "days from the Effective Date.", BODY))
    S.append(Paragraph(
        "6.2 The Contractor shall provide a Performance Security in the amount of 10 percent "
        "of the Contract Price, in the form of an unconditional bank guarantee, within fourteen "
        "(14) days after the Letter of Acceptance.", BODY))
    S.append(Paragraph(
        "6.3 If the Contractor fails to complete the Works within the Time for Completion, the "
        "Contractor shall pay liquidated damages at the rate of 0.1 percent of the Contract "
        "Price per day of delay, up to a maximum of 10 percent of the Contract Price.", BODY))
    S.append(Paragraph(
        "6.4 The Employer shall pay an Advance Payment of 15 percent of the Contract Price "
        "against an unconditional bank guarantee of equal amount.", BODY))
    S.append(Paragraph(
        "6.5 Interim payments shall be made monthly based on the progress of the Works. The "
        "Employer shall pay each interim payment certificate within 45 (forty-five) days after "
        "receipt of the Contractor's invoice.", BODY))
    S.append(Paragraph(
        "6.6 Retention of 5 percent shall be deducted from each interim payment until the "
        "Taking-Over Certificate is issued; one half of the retention shall be released at "
        "Taking-Over and the remainder after the Defects Liability Period.", BODY))
    S.append(Paragraph(
        "6.7 The Defects Liability Period shall be 365 (three hundred sixty-five) days from "
        "the date of Taking-Over.", BODY))
    reqs_a_gcc = [
        "The Contractor shall maintain Contractor's All Risks (CAR) insurance for the full replacement value of the Works throughout the construction period.",
        "The Contractor shall not subcontract more than thirty (30) percent of the Contract Price without the prior written approval of the Employer.",
        "The Contractor shall comply with all applicable occupational health and safety laws and shall implement an HSE plan approved by the Engineer before commencing work on Site.",
        "Any dispute arising under the Contract shall be finally settled by arbitration administered by BANI in Jakarta under Indonesian law.",
        "The Contractor shall submit monthly progress reports in the format prescribed by the Engineer not later than the seventh (7th) day of each month.",
    ]
    for i, r in enumerate(reqs_a_gcc):
        S.append(Paragraph(f"6.{i + 8} {r}", BODY))
    S += filler_clauses("6", ["definitions and interpretation", "contract documents priority",
                              "notices and communications", "care of the works", "site access",
                              "variations and adjustments", "measurement and valuation",
                              "suspension of works", "termination events", "force majeure",
                              "claims procedure", "governing law"], 28, start=13)
    S.append(PageBreak())

    S.append(Paragraph("SECTION VII - BIDDING FORMS", H1))
    S.append(Paragraph(
        "Form 1 - Letter of Bid. Form 2 - Bid Security Form (Bank Guarantee). Form 3 - "
        "Qualification Information Form. Form 4 - Price Schedule Summary. Form 5 - Declaration "
        "of Non-Blacklisting. Form 6 - Joint Venture Agreement Form. Bidders must complete and "
        "submit all forms without alteration to their wording.", BODY))
    S += filler_clauses("7", ["form completion instructions", "signing authority evidence",
                              "power of attorney requirements", "document legalisation"], 6, start=2)
    return S


FACTS_A = [
    {"key": "submission_deadline", "type": "submission_deadline", "value": "27 February 2026", "match": ["27 february 2026"]},
    {"key": "pre_bid_meeting", "type": "pre_bid_meeting", "value": "28 January 2026", "match": ["28 january 2026"]},
    {"key": "bid_security", "type": "bid_security", "value": "USD 150,000 (2 percent)", "match": ["150,000", "150000"]},
    {"key": "bid_validity", "type": "bid_validity", "value": "120 days", "match": ["120"]},
    {"key": "performance_security", "type": "performance_security", "value": "10 percent", "match": ["10 percent", "10%"]},
    {"key": "liquidated_damages", "type": "liquidated_damages", "value": "0.1 percent per day", "match": ["0.1 percent", "0.1%"]},
    {"key": "ld_cap", "type": "ld_cap", "value": "10 percent", "match": ["maximum of 10 percent", "maximum of 10%"]},
    {"key": "payment_terms", "type": "payment_terms", "value": "within 45 days", "match": ["45"]},
    {"key": "retention", "type": "retention", "value": "5 percent", "match": ["5 percent", "5%"]},
    {"key": "advance_payment", "type": "advance_payment", "value": "15 percent", "match": ["15 percent", "15%"]},
    {"key": "contract_duration", "type": "contract_duration", "value": "540 days", "match": ["540"]},
    {"key": "defects_liability_period", "type": "defects_liability_period", "value": "365 days", "match": ["365"]},
    {"key": "estimated_contract_value", "type": "estimated_contract_value", "value": "USD 7,500,000", "match": ["7,500,000", "7500000"]},
    {"key": "currency", "type": "currency", "value": "USD", "match": ["usd", "united states dollar"]},
]

REQS_A = [
    ("Technical", True, "two (2) similar EPC building projects"),
    ("Financial", True, "average annual turnover of at least USD 10,000,000"),
    ("Financial", True, "audited financial statements for the last three (3) years"),
    ("Technical", True, "Project Manager with at least ten (10) years of experience"),
    ("Technical", True, "Design Manager who is a licensed professional engineer"),
    ("Technical", True, "ISO 9001:2015 quality management certification"),
    ("Legal", True, "blacklisted or debarred by any government agency"),
    ("Legal", False, "Joint ventures are permitted with a maximum of three (3) members"),
    ("Scope", True, "geotechnical investigation of the Site"),
    ("Scope", True, "obtain all construction permits required under Indonesian law"),
    ("Scope", True, "construction programme in Primavera P6 or Microsoft Project format"),
    ("HSE", True, "full-time Safety Officer on Site"),
    ("Technical", True, "minimum compressive strength of 35 MPa"),
    ("Technical", True, "SNI 1726:2019"),
    ("Technical", True, "IEC 60364"),
    ("Technical", True, "building management system (BMS)"),
    ("Technical", True, "double-glazed low-e glass"),
    ("HSE", True, "Contractor's All Risks (CAR) insurance"),
    ("Legal", False, "not subcontract more than thirty (30) percent"),
    ("HSE", True, "implement an HSE plan approved by the Engineer"),
    ("Legal", True, "arbitration administered by BANI"),
    ("Scope", True, "monthly progress reports"),
    ("Commercial", True, "Performance Security in the amount of 10 percent"),
    ("Commercial", True, "Advance Payment of 15 percent"),
    ("Commercial", True, "Retention of 5 percent shall be deducted"),
]


# ----------------------------------------------------------------------------
# DOCUMENT B - Mining ore haulage services (fictional)
# ----------------------------------------------------------------------------
def doc_b():
    S = []
    S.append(Paragraph("SAMPLE DOCUMENT - FICTIONAL", WARN))
    S.append(Spacer(1, 6 * mm))
    S.append(Paragraph("REQUEST FOR QUOTATION", TITLE))
    S.append(Paragraph("Ore Haulage Services for the Kencana Nickel Mine", CENTER))
    S.append(Spacer(1, 4 * mm))
    S.append(Paragraph("Employer: PT Kencana Nickel Mining (a fictional company)", CENTER))
    S.append(Paragraph("Project: Kencana Nickel Mine, Central Sulawesi, Indonesia (fictional)", CENTER))
    S.append(Paragraph("RFQ No.: RFQ/MHS/2026/007", CENTER))
    S.append(Paragraph("Issued on: 20 January 2026", CENTER))
    S.append(PageBreak())

    S.append(Paragraph("SECTION I - INSTRUCTIONS TO BIDDERS", H1))
    S.append(Paragraph(
        "1.1 The Employer, PT Kencana Nickel Mining, invites Quotations from eligible service "
        "providers for the haulage of nickel ore from the mine pit to the ore stockpile and "
        "jetty, including road maintenance of the dedicated haul road (the \"Services\").", BODY))
    S.append(Paragraph(
        "1.2 The estimated contract value for the Services is IDR 48,000,000,000 (forty-eight "
        "billion Indonesian Rupiah) for the full contract period.", BODY))
    S.append(Paragraph(
        "1.3 Bidders must submit their Quotations on or before the deadline stated in the "
        "Quotation Data Sheet. Late Quotations will be rejected.", BODY))
    S.append(Paragraph(
        "1.4 A mandatory site visit will be held on 10 February 2026 at 09:00 hours (WITA) at "
        "the Kencana mine site office. Bidders who do not attend the site visit will be "
        "disqualified.", BODY))
    S.append(Paragraph(
        "1.5 Each Quotation must be accompanied by a Bid Security in the amount stated in the "
        "Quotation Data Sheet, in the form of a bank guarantee or insurance bond (surety bond).", BODY))
    S.append(Paragraph(
        "1.6 Quotations shall remain valid for the period stated in the Quotation Data Sheet.", BODY))
    S += filler_clauses("1", ["eligibility of bidders", "documents forming the quotation",
                              "clarification of the RFQ documents", "amendment of the RFQ documents",
                              "language of the quotation", "sealing and marking of quotations"], 14, start=7)
    S.append(PageBreak())

    S.append(Paragraph("SECTION II - QUOTATION DATA SHEET", H1))
    S.append(bds_table([
        ("Clause 1.2 - Estimated Contract Value", "IDR 48,000,000,000 for thirty-six (36) months"),
        ("Clause 1.3 - Deadline for Submission of Quotations", "20 March 2026 at 10:00 hours (WITA)"),
        ("Clause 1.4 - Mandatory Site Visit", "10 February 2026 at 09:00 hours (WITA), Kencana mine site office"),
        ("Clause 1.5 - Bid Security", "IDR 500,000,000 (five hundred million Indonesian Rupiah)"),
        ("Clause 1.6 - Quotation Validity Period", "90 (ninety) calendar days from the submission deadline"),
        ("Currency of Quotation", "Indonesian Rupiah (IDR)"),
        ("Language of Quotation", "English or Bahasa Indonesia"),
    ]))
    S.append(PageBreak())

    S.append(Paragraph("SECTION III - EVALUATION AND QUALIFICATION CRITERIA", H1))
    reqs_b_eval = [
        "The Bidder must have at least five (5) years of experience in mining haulage or earthworks services.",
        "The Bidder must have completed at least one (1) haulage contract with a minimum annual volume of 1,000,000 wmt of ore or overburden.",
        "The Bidder shall provide a fleet of at least forty (40) dump trucks with a minimum capacity of thirty (30) tonnes each, owned or under long-term lease.",
        "The Bidder must hold a valid IUJP (Mining Services Business License) issued by the Ministry of Energy and Mineral Resources.",
        "The Bidder shall appoint a Contract Manager with at least seven (7) years of experience in mining operations.",
        "The Bidder must demonstrate a lost time injury frequency rate (LTIFR) of less than 1.0 over the last three (3) years.",
    ]
    for i, r in enumerate(reqs_b_eval):
        S.append(Paragraph(f"3.{i + 1} {r}", BODY))
    S.append(PageBreak())

    S.append(Paragraph("SECTION IV - SCOPE OF SERVICES", H1))
    S.append(Paragraph(
        "4.1 The Service Provider shall haul nickel ore from the designated loading points in "
        "the pit to the ore stockpile (EFO) and to the jetty stockpile over a dedicated haul "
        "road of approximately 12 kilometres, with a planned production volume of 150,000 wmt "
        "per month.", BODY))
    reqs_b_scope = [
        "The Service Provider shall maintain the haul road, including grading at least twice per shift and dust suppression by water truck during dry conditions.",
        "The Service Provider shall weigh every load at the weighbridge and record tonnage data in the Employer's fleet management system in real time.",
        "The Service Provider shall provide all fuel, lubricants, tyres and spare parts required for the operation of its fleet.",
        "The Service Provider shall ensure that all drivers hold a valid SIM B2 driving license and a valid mine induction certificate (POP or equivalent).",
    ]
    for i, r in enumerate(reqs_b_scope):
        S.append(Paragraph(f"4.{i + 2} {r}", BODY))
    S += filler_clauses("4", ["loading operations at the pit", "haul cycle management",
                              "stockpile management support", "jetty loading support",
                              "workshop and maintenance facilities", "camp and catering for personnel",
                              "environmental controls on the haul road", "community road safety measures",
                              "emergency response support", "reporting of production data",
                              "equipment mobilisation", "equipment demobilisation"], 56, start=6)
    S.append(PageBreak())

    S.append(Paragraph("SECTION V - TECHNICAL AND HSE REQUIREMENTS", H1))
    reqs_b_tech = [
        "All haul trucks shall be equipped with a functioning GPS tracking system and fatigue monitoring device.",
        "The Service Provider shall implement a Journey Management Plan for all haulage activities.",
        "The Service Provider shall conduct daily pre-start inspections of every unit and submit the inspection records weekly.",
        "All personnel shall use personal protective equipment (PPE) including helmet, safety shoes, high-visibility vest and gloves at all times in the operational area.",
        "The Service Provider shall report every incident, near miss and unsafe condition to the Employer within twenty-four (24) hours.",
        "The Service Provider shall comply with the Employer's Mining Safety Management System (SMKP) and all applicable Indonesian mining safety regulations.",
    ]
    for i, r in enumerate(reqs_b_tech):
        S.append(Paragraph(f"5.{i + 1} {r}", BODY))
    S += filler_clauses("5", ["vehicle specifications", "driver competency assessments",
                              "fatigue management", "road signage and markings",
                              "spill prevention and response", "waste management at the workshop",
                              "noise and dust controls", "water management"], 40, start=7)
    S.append(PageBreak())

    S.append(Paragraph("SECTION VI - KEY CONTRACT TERMS", H1))
    S.append(Paragraph(
        "6.1 The Contract Period shall be 36 (thirty-six) months from the Commencement Date, "
        "with an option for the Employer to extend for a further twelve (12) months.", BODY))
    S.append(Paragraph(
        "6.2 The Service Provider shall provide a Performance Security in the amount of 5 "
        "percent of the total Contract Price within fourteen (14) days after signing the "
        "Contract.", BODY))
    S.append(Paragraph(
        "6.3 If the Service Provider fails to achieve the minimum monthly production volume "
        "of 135,000 wmt (90 percent of the planned volume), liquidated damages shall apply at "
        "the rate of 0.2 percent of the monthly contract value per day of shortfall, up to a "
        "maximum of 10 percent of the annual contract value.", BODY))
    S.append(Paragraph(
        "6.4 The Employer shall pay the Service Provider monthly in arrears based on the "
        "verified weighed tonnage. Payment shall be made within 30 (thirty) days after receipt "
        "of a correct invoice.", BODY))
    S.append(Paragraph(
        "6.5 No advance payment shall be made under this Contract. A mobilisation fee of 3 "
        "percent of the first year contract value shall be paid after the fleet has passed "
        "the Employer's commissioning inspection.", BODY))
    S.append(Paragraph(
        "6.6 The fuel price component of the unit rate shall be adjusted quarterly in "
        "accordance with the official Indonesian diesel price index (Bio Solar industri).", BODY))
    reqs_b_gcc = [
        "The Service Provider shall maintain vehicle insurance and third-party liability insurance with a minimum coverage of IDR 5,000,000,000 throughout the Contract Period.",
        "The Service Provider shall not assign or subcontract the whole of the Services; subcontracting of tyre and workshop services is permitted with the Employer's written approval.",
        "The Contract shall be governed by the laws of the Republic of Indonesia, and disputes shall be settled by arbitration in Makassar.",
        "The Service Provider shall submit weekly production and safety reports every Monday for the preceding week.",
    ]
    for i, r in enumerate(reqs_b_gcc):
        S.append(Paragraph(f"6.{i + 7} {r}", BODY))
    S += filler_clauses("6", ["definitions", "notices", "variations to the scope",
                              "suspension of services", "termination for default",
                              "termination for convenience", "force majeure", "confidentiality",
                              "anti-corruption compliance"], 20, start=11)
    S.append(PageBreak())

    S.append(Paragraph("SECTION VII - QUOTATION FORMS", H1))
    S.append(Paragraph(
        "Form 1 - Letter of Quotation. Form 2 - Bid Security Form. Form 3 - Fleet List and "
        "Ownership Evidence. Form 4 - Unit Rate Schedule (per wmt per kilometre). Form 5 - "
        "Experience Record Form. Form 6 - HSE Statistics Declaration. Bidders must complete "
        "and submit all forms.", BODY))
    S += filler_clauses("7", ["form completion instructions", "signing authority",
                              "document legalisation"], 4, start=2)
    return S


FACTS_B = [
    {"key": "submission_deadline", "type": "submission_deadline", "value": "20 March 2026", "match": ["20 march 2026"]},
    {"key": "site_visit", "type": "pre_bid_meeting", "value": "10 February 2026", "match": ["10 february 2026"]},
    {"key": "bid_security", "type": "bid_security", "value": "IDR 500,000,000", "match": ["500,000,000", "500000000"]},
    {"key": "bid_validity", "type": "bid_validity", "value": "90 days", "match": ["90"]},
    {"key": "performance_security", "type": "performance_security", "value": "5 percent", "match": ["5 percent", "5%"]},
    {"key": "liquidated_damages", "type": "liquidated_damages", "value": "0.2 percent per day", "match": ["0.2 percent", "0.2%"]},
    {"key": "ld_cap", "type": "ld_cap", "value": "10 percent", "match": ["maximum of 10 percent", "maximum of 10%"]},
    {"key": "payment_terms", "type": "payment_terms", "value": "within 30 days", "match": ["30"]},
    {"key": "contract_duration", "type": "contract_duration", "value": "36 months", "match": ["36"]},
    {"key": "estimated_contract_value", "type": "estimated_contract_value", "value": "IDR 48,000,000,000", "match": ["48,000,000,000", "48000000000"]},
    {"key": "currency", "type": "currency", "value": "IDR", "match": ["idr", "indonesian rupiah"]},
    {"key": "monthly_volume", "type": "production_volume", "value": "150,000 wmt per month", "match": ["150,000 wmt", "150000 wmt"]},
    {"key": "advance_payment", "type": "advance_payment", "value": "none (mobilisation fee 3 percent)", "match": ["no advance payment", "3 percent", "3%"]},
    {"key": "extension_option", "type": "extension_option", "value": "12 months", "match": ["twelve (12) months", "12 months"]},
]

REQS_B = [
    ("Technical", True, "five (5) years of experience in mining haulage"),
    ("Technical", True, "minimum annual volume of 1,000,000 wmt"),
    ("Technical", True, "fleet of at least forty (40) dump trucks"),
    ("Legal", True, "valid IUJP (Mining Services Business License)"),
    ("Technical", True, "Contract Manager with at least seven (7) years of experience"),
    ("HSE", True, "lost time injury frequency rate (LTIFR) of less than 1.0"),
    ("Scope", True, "maintain the haul road, including grading at least twice per shift"),
    ("Scope", True, "weigh every load at the weighbridge"),
    ("Scope", True, "provide all fuel, lubricants, tyres and spare parts"),
    ("HSE", True, "SIM B2 driving license"),
    ("Technical", True, "GPS tracking system and fatigue monitoring device"),
    ("HSE", True, "Journey Management Plan"),
    ("HSE", True, "daily pre-start inspections of every unit"),
    ("HSE", True, "personal protective equipment (PPE)"),
    ("HSE", True, "report every incident, near miss and unsafe condition"),
    ("HSE", True, "Mining Safety Management System (SMKP)"),
    ("Legal", True, "third-party liability insurance with a minimum coverage of IDR 5,000,000,000"),
    ("Legal", False, "subcontracting of tyre and workshop services is permitted"),
    ("Legal", True, "arbitration in Makassar"),
    ("Scope", True, "weekly production and safety reports every Monday"),
    ("Commercial", True, "Performance Security in the amount of 5 percent"),
    ("Commercial", True, "mobilisation fee of 3 percent"),
    ("Technical", True, "minimum capacity of thirty (30) tonnes each"),
    ("Scope", True, "haul road of approximately 12 kilometres"),
    ("Scope", True, "planned production volume of 150,000 wmt per month"),
]


def write_key(path, doc_id, title, facts, reqs):
    key = {
        "doc_id": doc_id,
        "title": title,
        "fictional": True,
        "commercial_facts": facts,
        "requirements": [
            {"id": f"{doc_id}-R{i + 1:02d}", "category": cat, "mandatory": mand,
             "signature": sig}
            for i, (cat, mand, sig) in enumerate(reqs)
        ],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(key, f, indent=2, ensure_ascii=False)


def main():
    a_pdf = os.path.join(SAMPLES, "sample_1_epc_office_building.pdf")
    b_pdf = os.path.join(SAMPLES, "sample_2_mining_haulage_services.pdf")
    build(a_pdf, doc_a())
    build(b_pdf, doc_b())
    write_key(os.path.join(SAMPLES, "sample_1_epc_office_building.key.json"),
              "SAMPLE1", "Design and Construction of a 12-Storey Office Building (EPC/Turnkey) - FICTIONAL SAMPLE",
              FACTS_A, REQS_A)
    write_key(os.path.join(SAMPLES, "sample_2_mining_haulage_services.key.json"),
              "SAMPLE2", "Ore Haulage Services for the Kencana Nickel Mine - FICTIONAL SAMPLE",
              FACTS_B, REQS_B)
    import pymupdf
    for p in (a_pdf, b_pdf):
        d = pymupdf.open(p)
        print(os.path.basename(p), "pages:", d.page_count)


if __name__ == "__main__":
    main()
