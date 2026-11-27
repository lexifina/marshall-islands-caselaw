# How this repository was made (Marshall Islands court decisions)

Written at the build of 2026-11-26, the day the Judiciary's pages and PDFs were read.

## Sources

| Source | Address | Retrieved | Terms |
| --- | --- | --- | --- |
| Judiciary of the Republic of the Marshall Islands: Recent Supreme Court decisions, Supreme Court decisions (Law Reports), Selected High Court decisions, Traditional Rights Court decisions | <https://rmicourts.org/supreme-court-decisions/recent-supreme-court-decisions/>, <https://rmicourts.org/supreme-court-decisions/>, <https://rmicourts.org/selected-high-court-decisions/>, <https://rmicourts.org/traditional-rights-court-decisions/> | 2026-11-26 | No terms of use stated; robots.txt disallows only /wp-admin/ |

Not used: PacLII (paclii.org/countries/mh.html) answers with a Cloudflare challenge; it was not got round. Some Supreme Court links point at the server's bare IP address (52.69.164.16), which did not answer; the same files were read from rmicourts.org.

User agent `LexifinaLawArchive/1.0`, three requests at a time, backing off on errors. 305 PDFs.

## How it is built

`tools/courts.py` lists the PDF links in each page's content (menus removed) with the case name, number and date the page gives next to them. `tools/fetch_courts.py` downloads them. `tools/caselaw_build.py` reads each PDF's text layer with PyMuPDF (text blocks as paragraphs), drops protected matters, and writes one commit per decision with `git fast-import`.

Commit dates (`Date-basis:` trailer): 103 from the Judiciary's listing, 23 from the yymmdd prefix of the file name, 29 from the date at the end of the decision, 70 from the PDF's creation date (no decision date found), 2 the retrieval day. Decisions run from 1986-06-20 to 2026.

## What is in it

227 files: 21 Supreme Court (opinions and orders, and the Marshall Islands Law Reports volumes 1 to 4 and digest as whole volumes), 37 High Court, 169 Traditional Rights Court (English and Marshallese texts as separate files).

## Excluded: protected matters (6)

Sexual offences and adoption proceedings, matched on the case name, file name and opening text (juvenile, adoption, custody, guardianship, minor child, sexual abuse or assault, rape, incest and similar):

- https://rmicourts.org/wp-content/uploads/240604-sct-cr-rmi-v-muller-22-1545-Opinion.pdf
- https://rmicourts.org/wp-content/uploads/240604-sct-cr-rmi-v-gold-21-1023-Opinion.pdf
- https://rmicourts.org/wp-content/uploads/2023/07/230711-RMI-v-Muller-Opinion.pdf
- https://rmicourts.org/wp-content/uploads/TRC-FPS-22-1973-re-coca-kn-and-pn-c-lemari-MHL.pdf
- https://rmicourts.org/wp-content/uploads/TRC-FPS-22-1973-re-coca-kn-and-pn-c-lemari-Eng.pdf
- https://rmicourts.org/wp-content/uploads/2021/10/TRC_CA_03_59_and-17_226_beaja-v-hitto-abner-v-jorkan_eng.pdf

## Held: no text layer (72; OCR not used)

- https://rmicourts.org/wp-content/uploads/2021/01/20.08.17JdgmntFrLblty.pdf
- https://rmicourts.org/wp-content/uploads/2019/09/190915-admd-ord-grntg-dnyg-msj-akmedova-v-akhmedov.pdf
- https://rmicourts.org/wp-content/uploads/2018/11/OrdrRegradingMotionToDismiss.pdf
- https://rmicourts.org/wp-content/uploads/2019/01/HCT_CA_16-139_MYJAC_2.pdf
- https://rmicourts.org/wp-content/uploads/Kabua-et-al-v-Mellwood-CA-2015-200.pdf
- https://rmicourts.org/wp-content/uploads/Re-Nitijela-35th-Constl-Reg-Sesn-CA-2014-47.pdf
- https://rmicourts.org/wp-content/uploads/Decree-of-Eligibility-to-Register-as-a-Citizen-CA-2014-105.pdf
- https://rmicourts.org/wp-content/uploads/LDA-payments-CA-2014-123.pdf
- https://rmicourts.org/wp-content/uploads/grounds-for-setting-aside-default-CA-2014-133.pdf
- https://rmicourts.org/wp-content/uploads/attorneys-must-be-reasonable-CA-2014-228.pdf
- https://rmicourts.org/wp-content/uploads/Jacob-v-Kendall-CA-2008-221.pdf
- https://rmicourts.org/wp-content/uploads/Re-Cit-of-Cayetano-CA-2011-193.pdf
- https://rmicourts.org/wp-content/uploads/Capelle-v-CMI-CA-2011-195.pdf
- https://rmicourts.org/wp-content/uploads/Abon-v-MISSA-CA-2012-025.pdf
- https://rmicourts.org/wp-content/uploads/Re-Cit-of-Tamuera-CA-2010-114.pdf
- https://rmicourts.org/wp-content/uploads/MISSA-v-Holly-CA-2012-008.pdf
- https://rmicourts.org/wp-content/uploads/RMI-v-Betwell-Cr-2013-003.pdf
- https://rmicourts.org/wp-content/uploads/RMI-v.-Lang-et-al.-CR-2010-020.pdf
- https://rmicourts.org/wp-content/uploads/RMI-v-Fang-Cr-2011-041.pdf
- https://rmicourts.org/wp-content/uploads/Re-Cit-of-Kiritano-CA-2009-239.pdf
- https://rmicourts.org/wp-content/uploads/Boreta-v-Constant-Finance-CA-2011-018.pdf
- https://rmicourts.org/wp-content/uploads/Libokmeto-Waser-v.-Makroro-CA-2012-123.pdf
- https://rmicourts.org/wp-content/uploads/MINJA-v-IMTC-CA-2011-032.pdf
- https://rmicourts.org/wp-content/uploads/Matthew-et-al-v-CEO-CA-2011-224.pdf
- https://rmicourts.org/wp-content/uploads/RMI-v-Mantiera-Cr-2011-013.pdf
- https://rmicourts.org/wp-content/uploads/Yandall-v-White-Rivers-Gold-CA-2010-158.pdf
- https://rmicourts.org/wp-content/uploads/RMI-v-Chen-Cr-2010-028.pdf
- https://rmicourts.org/wp-content/uploads/CEO-v-Simeon-CA-2008-068.pdf
- https://rmicourts.org/wp-content/uploads/Re-Nitijela-30th-Session-CA-2009-088-Judgment.pdf
- https://rmicourts.org/wp-content/uploads/Royal-Marshalls-Corp.-v.-AOG-CA-2008-108.pdf
- https://rmicourts.org/wp-content/uploads/Bill-et-al.-v-CEO-CA-2004-081.pdf
- https://rmicourts.org/wp-content/uploads/24.11.22-LomnaakUaakAnTRC.pdf
- https://rmicourts.org/wp-content/uploads/TRC-FPS-24-1336-Cit-Pet-by-Yee-On-Eng.pdf
- https://rmicourts.org/wp-content/uploads/2023/09/TRC-LD-22-21-alik-v-kintaro-amended-mar.pdf
- https://rmicourts.org/wp-content/uploads/2023/09/TRC-LD-22-21-alik-v-kintaro-amended-eng.pdf
- https://rmicourts.org/wp-content/uploads/2022/07/TRC_CA_20-329-mar_jorbon-v-Akira-Ans3220512.pdf
- https://rmicourts.org/wp-content/uploads/2021/12/TRC_CA_13-213_mar_malachi-v-abon.pdf
- https://rmicourts.org/wp-content/uploads/2021/08/TRC_CA_18-74_mar_amd_dissent_makroro-v-lani-et-al.pdf
- https://rmicourts.org/wp-content/uploads/2021/08/TRC_CA_18-74_mar_majority_makroro-v-lani-et-al.pdf
- https://rmicourts.org/wp-content/uploads/2019/01/TRC_CA_17-64_jekkar-v-jeppa_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_190_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_190_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_05_241_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_212_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_212_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_02_008_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_06_041_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_06_41_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_09_191_mar-.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_09_191_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_185_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_185_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_07_57_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_07_057_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_09_212_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_09_212_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_11_180_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_11_180_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_08_221_mar_added_q.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_08_221_eng_added_q.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_45_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_12_45_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_10_182_Mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_10_182_Eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_06_138_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_06-138_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_08_221_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_08-221_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_05_129_and_07-217_mar.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA-05_129_and_07-217_eng.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_00_025_Supp.pdf
- https://rmicourts.org/wp-content/uploads/TRC_CA_97_124.pdf

## Third pass (2026-11-27)

Script: [`tools/build3c.py`](tools/build3c.py).

- **Law Reports split into decisions.** Each decision reported in the Marshall Islands Law Reports, volumes 1 to 4 (already here as whole volumes under `supreme-court/reports/`), is also its own file, `supreme-court/<year>/milr-<vol>-<date>-<case>.md`, dated by the decision date printed in the report's heading (`Filed ...` where the heading gives both argument and filing dates): 140 decisions. Stipulations of dismissal and decisions without a heading date are not split out; protected matters are excluded; a decision whose date matches one already here is skipped.
- **Earlier Supreme Court and High Court decisions.** Decisions the Judiciary posted on rmicourts.org between 2017 and 2022 and no longer links: read from rmicourts.org where the file is still served, otherwise from the Internet Archive's capture (`Source-status: secondary copy`), because rmicourts.org answers 404. Dated by the date on the Judiciary's file name, else the date at the end of the decision; 31 added, the rest already reported in MILR, undated (11) or protected. Parties' briefs, records on appeal and notices were not taken.
- **Correction.** Two High Court decisions had been dated 2026-11-26, the day they were read. A `Kind: correction` commit removes them from `high-court/2026/`, and they are added again under the date each prints (2 August 2011; 25 February 2015).
## Correction (2026-11-27): decisions dated by PDF creation date

70 decisions had been dated by their PDF file's creation date, which is not the decision date. A `Kind: correction` commit removes them; 13 whose text prints the decision date are added back under that date; 57 are held until a date is found, listed in [`data/held-pdf-dated.json`](data/held-pdf-dated.json). Script: [`tools/fix_pdf_dates.py`](tools/fix_pdf_dates.py).

## What AI did and did not do

No model wrote, translated or corrected any decision text, and none runs at build time.
