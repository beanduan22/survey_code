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
| `final/checks/` | Coding, adaptive-evaluation, quality, and quoted-number checks, including the second coder's sample (`coding_sample.csv`). |
| `final/tables/` | Tables and table data used for the manuscript's reported counts. |
| `search/screen_auto.csv.gz` | The 14,699 merged search records with source and query fields. |
| `search/qgs_match.csv` | Matches for the 148 quasi-gold-standard works. |
| `search/scripts/` | Query definitions and search, merge, filter, recall, and snowballing scripts. Live search results can differ from the saved records. |
| `search/qac_definition.md` | Quality-assessment criteria and scoring levels. |
| `PRISMA_2020_checklist.md` | Locations of PRISMA 2020 items in the manuscript and package. |

The merged search records are saved; source-specific raw API exports and the full snowballing link graph are not included. The screening sheets and full-text decisions record the final selection.

The sheets in `final/fulltext/` record QAC5-QAC10 as -1, 0, or 1; the manuscript counts them as 0, 1, or 2 points and includes a work with at least 10 of the 12 points (`search/qac_definition.md`).

## Checks from the final data

The following scripts read `final/data/contributions_all.csv` directly and require Python 3.10 or later with no external packages:

```bash
python3 final/scripts/insight_counts.py
python3 final/scripts/evidence_chain.py
```

`insight_counts.py` prints the main corpus, security-effect, execution, and preservation counts. `evidence_chain.py` regenerates `final/tables/evidence_chain.csv` and `final/tables/evidence_chain_cells.tex`. Set `WORK` to another directory to write those two files elsewhere.
