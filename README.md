# Replication package

## Layout

| Path | Contents |
|---|---|
| `search/` | Database search, screening, quality assessment (QAC), snowballing, and coding of new works. |
| `search/scripts/` | Search runners (`run_openalex.py`, `run_arxiv.py`, `run_s2.py`), merge and automated screening, QAC and coding merges, bibliography building, snowballing (`snowball_fetch.py`, `snowball_screen.py`), inclusion rule (`strict_tier.py`, function `hou_reason`). |
| `search/raw/` | Raw search exports, gzip-compressed. |
| `search/screening/` | Title and abstract screening batches and decisions. |
| `search/qac/` | QAC batches, worker instructions, scores, browser re-scores, lead overrides. `search/qac_definition.md` is the rubric. |
| `search/coding/` | Coding instructions, batches, coded rows (`out/`), adjudication (`adjudication.tsv`). |
| `search/snowball/` | Forward and backward snowballing: seeds, links (gzip), automated screening, title/abstract decisions, flow counts. |
| `search/bib/` | Bibliography records, key map, venue overrides, page counts, preprint-upgrade checks. |
| `rebuild/` | Builds the dataset (`build_dataset.py`), section evidence units (`make_units.py`), statistics macros (`stats.py`), tables (`gen_tables.py`, `gen_summary.py`, `gen_rq4.py`), CSV export (`export_tables.py`), and the manuscript (`assemble.py`); `make.sh` runs the whole chain. |
| `rebuild/sections/` | Section sources of the manuscript (assembled into `latex/`). |
| `rebuild/contributions_all.csv` | Final corpus, one row per contribution. `contributions_qac.csv` is the set before the final criteria; `strict_excluded.tsv` gives the reason for every exclusion. |
| `rebuild/verify/` | Count logs and verification logs for every literal number in the text. |
| `per_study/` | One CSV per category of contribution plus `all_contributions.csv`. |
| `inputs/` | Coding table and manuscript of the earlier corpus (manual search), and its supplement. |

## Protocol summary

Inclusion and exclusion criteria, the QAC threshold, and snowballing are described in Section 2 of the manuscript and
implemented in `search/scripts/strict_tier.py`. Screening, QAC, and coding of new works were model-assisted under the written instructions in
`search/qac/INSTRUCTIONS.md`, `search/coding/INSTRUCTIONS.md`, and `search/snowball/SCREEN_RULES.md`. The authors
checked the codes that the final corpus keeps from this pipeline against the full text (`final/README.md`).

## Rerunning the search stage

The large search-stage files are stored gzip-compressed. Before rerunning the search or the snowballing, decompress
them, e.g. `find code/search -name '*.gz' -exec gunzip -k {} +`. API scripts read an optional contact address from the
`CONTACT_EMAIL` environment variable. Search results from live APIs will differ from the logged exports.
