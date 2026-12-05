# Test Document Sources

## Fictional samples (generated for this project)

| File | Pages | Description |
|---|---|---|
| `sample_1_epc_office_building.pdf` | 39 | Fictional ITB ITB/EPC/2026/014, design-and-build of a 12-storey office building for the fictional PT Nusantara Property Development. Labelled "SAMPLE DOCUMENT - FICTIONAL" on the cover and in every page footer. Ground truth: `sample_1_epc_office_building.key.json` (14 commercial facts, 25 requirements). |
| `sample_2_mining_haulage_services.pdf` | 28 | Fictional RFQ RFQ/MHS/2026/007, nickel ore haulage services for the fictional PT Kencana Nickel Mining. Labelled "SAMPLE DOCUMENT - FICTIONAL" on the cover and in every page footer. Ground truth: `sample_2_mining_haulage_services.key.json` (14 commercial facts, 25 requirements). |

## Real public tender documents (2025)

| File | Pages | Issuer / document | Issued | Source URL |
|---|---|---|---|---|
| `real_1_bpdlh_indonesia_rfb_2025.pdf` | 152 | Indonesian Environmental Fund (BPDLH), Ministry of Finance - Request for Bids (World Bank format, English), Non-Consulting Services: Event Organizers for the Dissemination of Government Regulation No. 27 of 2025, Mangroves for Coastal Resilience (M4CR), RFB No. 057/BPDLH/POKJA.PROJECT/2025 | 6 October 2025 | https://webapi-bpdlh.kemenkeu.go.id/storage/procurement/file/2025/10/18/TxIBghoAcY2ZdPYORAHifh8uREUOTmZA3tTcqdpG.pdf |
| `real_2_kemdiktisaintek_dokpil_2025.pdf` | 219 | Ministry of Higher Education, Science and Technology (Kemdiktisaintek) - Dokumen Pemilihan (LKPP format, Bahasa Indonesia) No. 1562.2/A6./-/LK.00.00/2-3/X/2025, construction of SMA Unggul Garuda, East Belitung | 23 October 2025 | https://admin-ppid.kemdiktisaintek.go.id/fs/uploads/dokumen-pbj/2026/sugar-beltim/tahap-pemilihan/49188eee-8d26-4cfc-b597-f623afdf0909.pdf |
| `real_3_banten_dokpil_2025.pdf` | 63 | Banten Provincial Government (DINDIKBUD) - Dokumen Pemilihan (LKPP format, Bahasa Indonesia) No. 10053892000/DOKPIL/Pokja.345-DINDIKBUD-PK/BPBJ/2025, construction of a new school unit (USB) SMAN 9 Kota Serang | 18 July 2025 | https://ppid.bantenprov.go.id/storage/document/dokumen-persyaratan-proses-pemilihan-pembangunan-usb-sman-9-kota-serang-202510011054.pdf |

Ground-truth keys for the real documents (`real_*.key.json`) were built by reading the
documents manually (Specific Procurement Notice, Bid Data Sheet, Lembar Data Pemilihan,
Lembar Data Kualifikasi, SSKK) and recording the values actually stated. Items the
documents deliberately leave to the e-procurement portal schedule (SPSE) or leave blank
in template annexes are excluded from the keys and explained in each key file's `notes`.

## Sources that could not be downloaded (reported honestly)

- **Power Grid Bangladesh (PGCB), PTSIREP Package-2 complete bidding document (16 Sep 2025)** -
  the ERP server at erp.powergrid.gov.bd terminated the connection from this machine
  (curl: empty reply from server, retried twice including with a browser user agent).
- **Nepal, Department of Roads, SRCTIP bidding document (issued 21 Nov 2025)** -
  the full document is only reachable behind the e-GP (bolpatra) login / a Google Drive
  share, not as a public direct PDF.
- **ADB portal** - the documents found there were 2-page Invitations for Bids
  (announcements), not complete bidding documents, so they were not usable as test inputs.

Consequence: all three real documents are Indonesian (two LKPP Dokpil in Bahasa
Indonesia, one World Bank RFB in English). This is reported as a limitation, not hidden.
