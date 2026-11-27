# Marshall Islands: court decisions in git

Decisions of the courts of the Republic of the Marshall Islands as a git history: one file per decision, one commit per decision on the day it was given, with the court as the commit's author. Private for now.

**What is in it now:** the decisions the Judiciary publishes at [rmicourts.org](https://rmicourts.org/): the Supreme Court's decisions since 2017 and the Marshall Islands Law Reports (volumes 1 to 4 and the digest, with each reported decision since 1982 also as its own file), the High Court's selected decisions, and the Traditional Rights Court's decisions, many in both English and Marshallese. Counts and held items are in [REPRODUCE.md](REPRODUCE.md).

| Folder | What it holds | Example |
| --- | --- | --- |
| `supreme-court/<year>/` | Supreme Court opinions and orders | `supreme-court/2026/alik-v-abner-25-297-opn.md` |
| `supreme-court/reports/` | Marshall Islands Law Reports (MILR), whole volumes as published | `supreme-court/reports/milr_vol_1_rev_12_31_07.md` |
| `high-court/<year>/` | Selected High Court decisions | |
| `traditional-rights-court/<year>/` | Traditional Rights Court opinions; `_mar` / `mhl` files are the Marshallese text | |

Files are named after the Judiciary's own PDF. Each file starts with the court, case number, date, language and source link, then the text as the PDF's text layer gives it.

## Dates

Each commit is dated at noon, Pacific/Majuro, on the decision date, given in its `Decided:` trailer; `Date-basis:` says where it comes from: the Judiciary's listing, the yymmdd prefix of the file name, the date at the end of the decision, or (last resort) the PDF's creation date.

## What it does not show

- Decisions in protected matters (juvenile, adoption, custody, guardianship, sexual offences and similar): excluded.
- Scanned decisions without a text layer: not OCR'd.
- Decisions the Judiciary does not publish online; PacLII's Marshall Islands collection was not read (it answers with a Cloudflare challenge).

## Licence

See [LICENSE](LICENSE).
