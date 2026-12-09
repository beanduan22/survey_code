# Code and data

## Layout

| Path | Contents |
|---|---|
| `final/` | Data, sheets, checks, scripts, and tables of the final corpus (181 works, 260 contributions). See `final/README.md`. |
| `search/scripts/` | Search strings (`search_terms.py`), search runners (`run_openalex.py`, `run_arxiv.py`, `run_s2.py`), merging (`merge.py`), automated filters (`screen_auto.py`), QGS recall (`qgs_recall.py`), and snowballing (`snowball_fetch.py`, `snowball_screen.py`). |
| `search/raw_openalex.tar`, `search/raw_arxiv.tar`, `search/raw_s2.tar` | Raw search exports, one archive per source (`search/raw/`). |
| `search/candidates.csv.gz` | The 30,810 exported records merged into 14,699. |
| `search/screen_auto.csv.gz` | The merged records with the outcome of the automated filters. |
| `search/qgs_match.csv` | The 148 QGS works matched against the merged records. |
| `search/flow.json` | Counts per source and query, and the selection counts of the earlier pipeline. The counts of the final selection are in the manuscript (Figure 2) and in `final/`. |
| `search/snowball.tar` | Forward and backward snowballing (`search/snowball/`): seeds, links, automated filters, screening rules, title and abstract decisions, flow counts. |
| `search/qac_definition.md` | Quality criteria QAC1 to QAC10 with their scoring levels. `final/README.md` gives the rule that the manuscript applies to the scores. |
| `search/qac_merged.csv` | Quality scores of the earlier pipeline. |
| `search/bib/earlier_references.bib` | Bibliography of the earlier dataset, read by `final/scripts/venue_filter.py`. |
| `rebuild/` | Dataset of the earlier pipeline (`contributions_all.csv`; before its final criteria, `contributions_qac.csv`, with the reason for every exclusion in `strict_excluded.tsv`; `system_form.tsv`) and two modules that `final/recompute.sh` uses (`sensitivity.py`, `forms.py`). |
| `inputs/` | Coding table of the 148 QGS works (manual search, 2026-10-19) and the codebook that defines its codes. |
| `per_study/all_contributions.csv` | The earlier dataset, one row per contribution. |
| `earlier_pipeline.tar.gz` | Other records of the earlier pipeline, unchanged: title and abstract screening batches and decisions (`search/screening/`); quality-assessment instructions, batches, and scores (`search/qac/`); coding instructions, batches, coded rows, and adjudication (`search/coding/`); key map, venue overrides, and page counts (`search/bib/`); the scripts of these steps (`search/scripts/`); the script that assembled the dataset, its inputs, and the earlier side tables (`rebuild/`); per-category exports (`per_study/`); and the supplement of the QGS coding (`inputs/supplement_2026-10-19/`). |

## Protocol summary

The inclusion and exclusion criteria, the quality threshold, and snowballing are described in Section 2 of the
manuscript. In the earlier pipeline, screening, QAC, and coding of new works were model-assisted under the written
instructions in `search/qac/INSTRUCTIONS.md`, `search/coding/INSTRUCTIONS.md` (both in `earlier_pipeline.tar.gz`),
and `search/snowball/SCREEN_RULES.md` (in `search/snowball.tar`). The authors checked the codes that the final
corpus keeps from this pipeline against the full text (`final/README.md`).

## Archives

The archives are stored unextracted because they hold many small files. To restore them in place, run from the
repository root:

```bash
for f in code/search/*.tar code/earlier_pipeline.tar.gz; do tar -xf "$f"; done
```

## Rerunning the search stage

Extract the archives first. The large search-stage files are gzip-compressed; decompress them before rerunning the
merge or the snowballing, e.g. `find code/search -name '*.gz' -exec gunzip -k {} +`. API scripts read an optional
contact address from the `CONTACT_EMAIL` environment variable. Search results from live APIs will differ from the
logged exports.
