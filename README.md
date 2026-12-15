# Security of Code Models, Code LLMs, and Coding Agents

Data and code for the systematic literature review. The final corpus contains 181 works and 260 evaluated contributions.

## Repository contents

| Path | Contents |
| --- | --- |
| `final/data/final_corpus.csv` | The 181 included works. |
| `final/data/contributions_all.csv` | The 260 coded attack, risk, defense, and evaluation-resource contributions, with findings and source locators. |
| `final/codebook.md` | Definitions of contribution roles, preservation support, and outcome oracles. The final data use `F` for formal preservation support; the manuscript calls this `P`. |
| `final/screening/` | Saved term- and venue-filter decisions, title and abstract screening sheets, and the record key. |
| `final/fulltext/` | Full-text decisions, quality scores, QGS additions, and coding rows for the contributions added at full-text assessment. |
| `final/checks/` | Coding, adaptive-evaluation, quality, and quoted-number checks. |
| `final/tables/` | Tables and table data used for the manuscript's reported counts. |
| `search/screen_auto.csv.gz` | The 14,699 merged search records with source and query fields. |
| `search/qgs_match.csv` | Matches for the 148 quasi-gold-standard works. |
| `search/scripts/` | Query definitions and search, merge, filter, recall, and snowballing scripts. Live search results can differ from the saved records. |
| `search/qac_definition.md` | Quality-assessment criteria and scoring levels. |
| `PRISMA_2020_checklist.md` | Locations of PRISMA 2020 items in the manuscript and package. |

The merged search records are saved; source-specific raw API exports and the full snowballing link graph are not included. The screening sheets and full-text decisions record the final selection. `final/tables/` contains the saved output of the analyses that used records outside the final corpus.

The sheets in `final/fulltext/` record QAC5-QAC10 as -1, 0, or 1; the manuscript counts them as 0, 1, or 2 points and includes a work with at least 10 of the 12 points (`search/qac_definition.md`).

Agreement on the 32 sampled contributions (`final/checks/coding_sample.csv`): Cohen's kappa is 0.95 for the role (31/32), 0.87 for the entry point (29/32), 1.00 for X (32/32), 0.87 for R or L alone (30/32), 0.38 for R (27/32), 0.55 for L (25/32), and 0.56 for preservation support (24/32; all eight disagreements concern whether the field applies); pooled, 198/224 values (88.4%), mean kappa 0.74.

## Checks from the final data

The following scripts read `final/data/contributions_all.csv` directly and require Python 3.10 or later with no external packages:

```bash
python3 final/scripts/insight_counts.py
python3
