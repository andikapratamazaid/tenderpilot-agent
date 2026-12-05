# TenderPilot Evaluation Report

Measured against hand-built ground-truth keys for each document. Misses are listed, not hidden.

## Why the misses happen (verified causes)

1. **Literal signature matching.** Requirement recall uses normalised substring
   matching between the key signature and extracted matrix rows. Signatures that
   paraphrase the document's wording (e.g. "Contractor's All Risks (CAR) insurance",
   "arbitration administered by BANI") miss even when a similar row exists.
2. **Fact-restating requirements are counted as fact rows.** Several key requirements
   in the fictional samples restate commercial facts (performance security %,
   advance %, retention %, mobilisation fee). The engine does surface them - as
   fact-derived matrix rows, which this evaluation deliberately excludes from
   requirement-row matching. They are misses by metric definition, not by absence.
3. **Obligation-verb harvesting.** The requirement harvester keys on obligation
   markers (shall / must / wajib / harus / disyaratkan ...). Qualification lists in
   the Indonesian Dokpil (LDK) and Section III of the World Bank SPD phrase many
   criteria as noun phrases or "Memiliki ..." list items with no obligation verb in
   the same sentence (Kemampuan Dasar, Sisa Kemampuan Paket, ISO 9001, akta
   pendirian), so they are skipped. This is the main cause of the low requirement
   recall on real_1 (25%) and the real_2/real_3 list-item misses.
4. **Document typesetting quirks.** real_2 prints its bid security as
   "Rp . 6.654.364.560" (space and full stop after "Rp"), which breaks the money
   pattern; its liquidated damages are stated as the fraction "1/1000" with no
   percent sign, which the percent-based LD extractor does not read. Both cover
   dates (real_2, real_3) are stated without the issuance keywords the date-role
   extractor looks for.
5. **No extractor for extension options.** sample_2's 12-month extension option is
   the one missed fictional fact: the engine has no fact type for it.
6. **Matrix precision vs key is a floor, not a true precision.** The hand-built keys
   list 12-25 requirements per document, while the matrix harvests every
   obligation-like sentence (60-175 rows). Most non-matching rows are genuine
   requirements that are simply not in the small key, so the 2-17% figures
   understate real precision. They are reported anyway, unadjusted.
7. **Template boilerplate noise (real_1).** The World Bank SPD contains generic
   ITB boilerplate next to the filled Bid Data Sheet, so the extractor also
   surfaces template values (e.g. bid validity "(56) days", "(28) days" from ITB
   text) alongside the governing BDS values (21 days). The BDS value is present
   and is what the key scores; the noise is a known limitation of rule-based
   extraction on template documents.

| Document | Pages | Fact recall | Requirement recall | Matrix precision vs key | Go/No-Go |
|---|---|---|---|---|---|
| sample_1_epc_office_building | 39 | 100% | 68% | 11% | 85.0 (GO) |
| sample_2_mining_haulage_services | 28 | 93% | 76% | 11% | 93.0 (GO) |
| real_1_bpdlh_indonesia_rfb_2025 | 152 | 100% | 25% | 2% | 80.5 (GO) |
| real_2_kemdiktisaintek_dokpil_2025 | 219 | 62% | 58% | 5% | 78.0 (GO) |
| real_3_banten_dokpil_2025 | 63 | 83% | 67% | 17% | 72.5 (GO WITH NOTES) |

## sample_1_epc_office_building

Commercial facts: 14/14 found.
Requirements: 17/25 found.
- MISSED requirement SAMPLE1-R18: Contractor's All Risks (CAR) insurance
- MISSED requirement SAMPLE1-R19: not subcontract more than thirty (30) percent
- MISSED requirement SAMPLE1-R20: implement an HSE plan approved by the Engineer
- MISSED requirement SAMPLE1-R21: arbitration administered by BANI
- MISSED requirement SAMPLE1-R22: monthly progress reports
- MISSED requirement SAMPLE1-R23: Performance Security in the amount of 10 percent
- MISSED requirement SAMPLE1-R24: Advance Payment of 15 percent
- MISSED requirement SAMPLE1-R25: Retention of 5 percent shall be deducted

## sample_2_mining_haulage_services

Commercial facts: 13/14 found.
- MISSED fact `extension_option` (expected: 12 months)
Requirements: 19/25 found.
- MISSED requirement SAMPLE2-R17: third-party liability insurance with a minimum coverage of IDR 5,000,000,000
- MISSED requirement SAMPLE2-R18: subcontracting of tyre and workshop services is permitted
- MISSED requirement SAMPLE2-R19: arbitration in Makassar
- MISSED requirement SAMPLE2-R20: weekly production and safety reports every Monday
- MISSED requirement SAMPLE2-R21: Performance Security in the amount of 5 percent
- MISSED requirement SAMPLE2-R22: mobilisation fee of 3 percent

## real_1_bpdlh_indonesia_rfb_2025

Commercial facts: 6/6 found.
Requirements: 3/12 found.
- MISSED requirement R1: members in the Joint Venture
- MISSED requirement R3: Bid Security shall not be required
- MISSED requirement R4: Beneficial Ownership Disclosure Form
- MISSED requirement R6: confirmation of authorization to sign
- MISSED requirement R8: additional documents in its Bid
- MISSED requirement R9: pay liquidated damages
- MISSED requirement R10: furnish the Performance Security
- MISSED requirement R11: Average Annual Turnover
- MISSED requirement R12: net of other contractual commitments

## real_2_kemdiktisaintek_dokpil_2025

Commercial facts: 5/8 found.
- MISSED fact `issue_date` (expected: 23 Oktober 2025)
- MISSED fact `bid_security` (expected: Rp 6.654.364.560 (3% dari HPS, LDP I))
- MISSED fact `liquidated_damages` (expected: 1/1000 (0,1%) dari nilai kontrak per hari keterlambatan (SSKK))
Requirements: 7/12 found.
- MISSED requirement R3: Kemampuan Dasar
- MISSED requirement R4: Sisa Kemampuan Paket
- MISSED requirement R5: Tidak masuk dalam Daftar Hitam
- MISSED requirement R7: ISO 9001
- MISSED requirement R11: akta pendirian perusahaan

## real_3_banten_dokpil_2025

Commercial facts: 5/6 found.
- MISSED fact `issue_date` (expected: 18 Juli 2025)
Requirements: 8/12 found.
- MISSED requirement R1: jumlah anggota KSO
- MISSED requirement R2: Tingkat Komponen Dalam Negeri
- MISSED requirement R5: dukungan bahan
- MISSED requirement R7: personel manajerial