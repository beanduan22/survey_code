# Security of Code Models, Code LLMs, and Coding Agents: A Systematic Literature Review of Attacks, Defenses, and How They Are Evaluated

Replication package (2026-12-09). The final corpus has 181 works and 260 contributions.

| Path | Contents |
|---|---|
| `final/` | Data behind the manuscript: final corpus, screening sheets, full-text assessment with quality scores, coding sheets, checks, scripts, and tables. |
| `search/` | Search stage: search strings and scripts (`scripts/`), the merged search records (`screen_auto.csv.gz`), and the quality criteria (`qac_definition.md`). |
| `rebuild/`, `inputs/`, `per_study/` | Files of the earlier pipeline that the scripts in `final/` read (see "Earlier pipeline"). |
| `PRISMA_2020_checklist.md` | Where the manuscript reports each item of the PRISMA 2020 checklist. |

Recompute the tables and counts (Python 3.10+, standard library only):

```bash
bash final/recompute.sh
```

## Selection

1. Search and merging (`search/scripts/`): the three query families of `search_terms.py` were run on OpenAlex,
   arXiv, and Semantic Scholar; the 30,810 exported records were merged into 14,699. `search/screen_auto.csv.gz`
   has one row per merged record, with its sources and queries. `search/flow.json` gives the counts per source and
   query, followed by the selection counts of the earlier pipeline; the counts of the final selection are in the
   manuscript (Figure 2) and below. `search/qgs_match.csv` matches the 148 QGS works against the merged records.
2. Term filters: the term filters of the earlier pipeline keep 3,755 records (`final/screening/term_filter_key.csv`).
   `final/scripts/term_filters.py` adds five title terms (intellectual property, infring, consent, inclusion, safe);
   with them 3,776 records pass (`final/screening/term_filter_key_extended.csv`). The records whose outcome the
   added terms change are listed in `final/screening/phase2_extension_log.csv`.
3. `final/scripts/venue_filter.py` applies the venue criterion E10 (CCF class A, 7th edition, or ICORE2026 A*, main
   track) to the venue field and keeps 1,446 of the 3,755 records (`final/screening/venue_filter.csv`,
   `venue_filter_log.json`); with the added terms 1,457 records are kept, 11 more.
4. Title screening of 1,445 records and abstract screening of 771 records, two sheets per phase
   (`final/screening/title_screening_{1,2}.csv`, `abstract_screening_{1,2}.csv`). A record moved on unless both
   sheets excluded it. The sheets were drawn from a first run of the venue filter that kept 1,445 records;
   `final/screening/screening_key.csv` maps their identifiers to candidate identifiers. The record added by the
   corrected filter is out of scope (manuscript, Section 2.3). The 11 records kept because of the added terms were
   screened in `final/screening/screening_extension_{1,2}.csv` (title and abstract decisions in one sheet per
   author).
5. Full-text assessment with the quality scores (`final/fulltext/fulltext_assessment.csv`; F594-F596 are the
   records added by the extended terms), the re-scored records (`rescored.csv`), the additional works
   (`additional_works.csv`: QGS works that the search had not returned and works found by snowballing), and the
   QGS works that the search had not returned (`qgs_not_returned.csv`). `score_changes.csv` lists the scores and
   venue confirmations that the authors changed on 2026-12-01 and 2026-12-07. `rescored.csv` holds 32 of the 62
   works that the first pass placed below the threshold. On 2026-12-07 the authors re-scored the other 30 on full
   text in the same way (among them EaTVul, F185, and Oh et al., F069), and also `pi2022robustness` in
   `additional_works.csv`; none reached the threshold, so their scores stand as recorded. The sheets record
   QAC5-QAC10 as -1, 0, or 1 (`search/qac_definition.md`); the quality score counts them as 0, 1, or 2 points, and
   a work is included with at least 80% of the 12 points (10). Of the 25 works below the threshold, 20 were coded;
   F003, F160, F265, F560, and F587 were not, and `final/scripts/cutoff_sensitivity.py` leaves them out.
6. `final/scripts/build_corpus.py` assembles the 181 works (`final/data/final_corpus.csv`).

## Files in `final/`

| Path | Contents |
|---|---|
| `data/contributions_all.csv` | Final corpus, one row per contribution. Preservation support uses the manuscript's codes, except that a formal proof is written `F` (`P` in the manuscript). The finding note of the two AFRAIDOOR rows gives the human-study times in minutes, as in the paper (corrected on 2026-12-07 from "seconds"). Also corrected on 2026-12-07: the finding notes and locators of the two TIP rows, which now follow the cited version (arXiv v6: six coding agents, Prompt-Guard-2 run as a detector) instead of the first version's seven clients; the material, mechanism, finding, and locator of the LangShield row, which follow the ICSE version (database permission hardening is not adopted there); and the accuracy range of the SLODA defense row, which now covers all six held-out attacks. The adaptive field: for defenses, both authors coded it independently for all 129 defenses on 2026-12-08 and agreed on the final codes (`checks/adaptive_coding.csv`); for attacks, `yes` marks the seven attacks built against a named defense (AFRAIDOOR, PwS, and Ye et al.'s sabotage attack were decided by both authors on 2026-12-08); it is `n/a` for risk studies and evaluation resources. |
| `data/system_form.tsv`, `defense_origin.tsv`, `exec_defense_stage.tsv`, `operator_class.tsv`, `vuln_detection_targets.tsv` | Side tables: system form, origin of each defense evaluation, stage of each runtime defense, operator class of each program-transformation attack, attacks on vulnerability detection. |
| `data/field_overrides.tsv` | Field corrections with reasons. The last five rows remove preservation support from five defenses after the re-check in `checks/preservation_defenses_recheck.csv`. The adaptive codes of the corpus defenses are in `checks/adaptive_coding.csv` instead. |
| `data/final_corpus.csv` | The 181 works and their source. |
| `data/added_rows.tsv` | Source of the codes of the 14 contribution rows added since the 174-work version, and the fields changed from that source. |
| `screening/` | Inputs and outputs of the venue filter, the screening key, and the title and abstract screening sheets. |
| `fulltext/` | Full-text assessment sheet with quality scores, re-scored records, additional works, QGS works not returned by the search, and the coding sheet of the newly coded works (`newly_coded_works.csv`). |
| `checks/` | Second-coder sample (`coding_sample.csv`); re-check of the codes E, T, adaptive, and system form (`critical_codes_recheck.csv`); two-author coding of adaptive evaluation for all 129 defenses (`adaptive_coding.csv`); checks of the side tables (`*_check.tsv`); quality-score sample; checks of numbers quoted in the text; re-check of the 40 defenses coded for preservation support, several rows of which are marked provisional in their notes. |
| `tables/` | Tables written by `recompute.sh`. The manuscript's Table 6 takes its oracle cells from `evidence_chain_cells.tex`, Table 9 is built from `sensitivity.tex` (without its adaptive row) and `stats_sens.tex`, and Table 10 from `cutoff_sensitivity_rows.tex`. |

In `fulltext/fulltext_assessment.csv`, `key` is the citation key of a work that was already in the earlier dataset.
The columns `check (flag_fulltext.py)` and `suggested include / code` come from `scripts/flag_fulltext.py`, a
venue-list rule and a list of duplicate records; `build_corpus.py` excludes a record whose suggestion starts with
`no`.

## Earlier pipeline

The final corpus was derived from an earlier pipeline (2026-11-19; 263 works, 348 contributions) that ran on the same
search. In that pipeline, screening, quality assessment, and coding of new works were model-assisted under written
instructions. Contributions of works that were already in the earlier dataset keep its codes, except adaptive
evaluation (see `final/data/contributions_all.csv`); the authors checked these codes against the full text. The
other 64 contributions were coded by the authors in `final/fulltext/newly_coded_works.csv`. The scripts in `final/`
were written with an AI assistant (Claude).

This repository holds the files of the earlier pipeline that the scripts in `final/` read:

| Path | Contents |
|---|---|
| `rebuild/` | Earlier dataset (`contributions_all.csv`; before its final criteria, `contributions_qac.csv`, with the reason for every exclusion in `strict_excluded.tsv`; `system_form.tsv`) and two modules that `final/recompute.sh` uses (`sensitivity.py`, `forms.py`). |
| `per_study/all_contributions.csv` | The earlier dataset, one row per contribution. |
| `inputs/` | Coding table of the 148 QGS works (manual search, 2026-10-19) and the codebook that defines its codes. |
| `search/qac_merged.csv` | Quality scores of the earlier pipeline. |
| `search/bib/earlier_references.bib` | Bibliography of the earlier dataset, read by `final/scripts/venue_filter.py`. |

## Recomputing

```bash
bash final/recompute.sh
```

lays `final/data/` over a copy of `rebuild/` in `final/work/` and runs, in order:

| Script (`final/scripts/`) | Output |
|---|---|
| `term_filters.py` | Phase 2 and Phase 3 counts with the original and the extended title terms (Figure 2). |
| `gen_rq4.py` | `rq4_basis.tex`, `rq4_evidence.tex`, `rq4_preservation.tex` (Section 6). It counts the rows of `fulltext/newly_coded_works.csv`, which have no record in the earlier QAC log, as coded from the full text. |
| `sensitivity_groups.py` | `sensitivity.tex`, `form_evidence.tex`, `stats_sens.tex`: the included corpus and three groups of coded works outside it (Tables 7 and 9). The works outside the corpus keep the codes of the earlier pipeline, adaptive evaluation included. |
| `build_corpus.py` | `work/final_corpus.csv`, equal to `data/final_corpus.csv`, and the Phase 6 exclusions by reason (Figure 2). |
| `agreement.py` | Agreement statistics of Section 2.4: on the 32 sampled contributions, Cohen's kappa is 0.95 for the role (31/32), 0.87 for the entry point (29/32), 1.00 for X (32/32), 0.87 for R or L alone (30/32), 0.38 for R (27/32), 0.55 for L (25/32), and 0.56 for preservation support (24/32; all eight disagreements concern whether the field applies); pooled, 198/224 values (88.4%), mean kappa 0.74. It also computes the two-author coding of adaptive evaluation. |
| `insight_counts.py` | Counts behind Sections 6 and 7. |
| `evidence_chain.py` | `evidence_chain.csv`, `evidence_chain_cells.tex`: contributions of each group of Tables 4 and 5 by outcome oracle (Table 6). |
| `cutoff_sensitivity.py` | `cutoff_sensitivity.csv`, `cutoff_sensitivity_rows.tex`: headline counts at quality thresholds of 8 to 12 points and without QAC9 and QAC10 (Table 10); the CSV also gives security effects among the contributions that run model output. |

The outputs are identical to the files in `final/tables/`. The venue filter is rerun with

```bash
python3 final/scripts/venue_filter.py . final/screening/term_filter_key.csv OUT_DIR
```
