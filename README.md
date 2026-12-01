# Final corpus (181 works, 257 contributions)

Data behind the current manuscript (`TOSEM_full/main.tex`). The rest of `code/` is the earlier pipeline
(2026-11-19; 263 works, 348 contributions), from which the final corpus was derived; it is unchanged.

## Selection

1. Search and deduplication are those of the earlier pipeline (`code/search/`): 30,810 records, 14,699 after
   merging. The term filters of that pipeline keep 3,755 records (`screening/term_filter_key.csv`).
   `scripts/term_filters.py` adds five title terms (intellectual property, infring, consent, inclusion, safe); with
   them 3,776 records pass (`screening/term_filter_key_extended.csv`). The records whose outcome the added terms
   change are listed in `screening/phase2_extension_log.csv`.
2. `scripts/venue_filter.py` applies the venue criterion E10 (CCF class A, 7th edition, or ICORE2026 A*, main
   track) to the venue field and keeps 1,446 of the 3,755 records (`screening/venue_filter.csv`,
   `venue_filter_log.json`); with the added terms 1,457 records are kept, 11 more.
3. Title screening of 1,445 records and abstract screening of 771 records, two sheets per phase
   (`screening/title_screening_{1,2}.csv`, `abstract_screening_{1,2}.csv`). A record moved on unless both sheets
   excluded it. The sheets were drawn from a first run of the venue filter that kept 1,445 records;
   `screening/screening_key.csv` maps their identifiers to candidate identifiers. The record added by the corrected
   filter is out of scope (manuscript, Section 2.3). The 11 records kept because of the added terms were screened
   in `screening/screening_extension_{1,2}.csv` (title and abstract decisions in one sheet per author).
4. Full-text assessment with the quality scores (`fulltext/fulltext_assessment.csv`; F594-F596 are the records
   added by the extended terms), the re-scored records (`rescored.csv`), the additional works
   (`additional_works.csv`), and the QGS works that the search had not returned (`qgs_not_returned.csv`).
   `score_changes.csv` lists the scores and venue confirmations the first author changed on 2026-12-01.
5. `scripts/build_corpus.py` assembles the 181 works (`data/final_corpus.csv`).

## Files

| Path | Contents |
|---|---|
| `data/contributions_all.csv` | Final corpus, one row per contribution. |
| `data/system_form.tsv`, `defense_origin.tsv`, `exec_defense_stage.tsv`, `operator_class.tsv`, `vuln_detection_targets.tsv` | Side tables: system form, origin of each defense evaluation, stage of each runtime defense, operator class of each program-transformation attack, attacks on vulnerability detection. |
| `data/field_overrides.tsv` | Field corrections with reasons. The last five rows remove preservation support from five defenses after the re-check in `checks/preservation_defenses_recheck.csv`. |
| `data/final_corpus.csv` | The 181 works and their source. |
| `data/added_rows.tsv` | Source of the codes of the 13 contribution rows added since the 174-work version, and the fields changed from that source. |
| `data/coded_from_abstract.csv` | Nine contributions of five works whose fields other than the role were coded from the abstract by an AI assistant (Claude); the manuscript reports them as coded from the abstract (Section 2.4). |
| `screening/` | Inputs and outputs of the venue filter, the screening key, and the title and abstract screening sheets. |
| `fulltext/` | Full-text assessment sheet with quality scores, re-scored records, additional works, QGS works not returned by the search, and the coding sheet of the newly coded works (`newly_coded_works.csv`). |
| `checks/` | Second-coder sample (`coding_sample.csv`); re-check of the codes E, T, adaptive, and system form (`critical_codes_recheck.csv`); checks of the side tables (`*_check.tsv`); quality-score sample; checks of numbers quoted in the text; re-check of the 40 defenses coded for preservation support, several rows of which are marked provisional in their notes. |
| `tables/` | Tables written by `recompute.sh`. The manuscript's Table 9 is built from `sensitivity.tex` and `stats_sens.tex`. |

In `fulltext_assessment.csv`, `key` is the citation key of a work that was already in the earlier dataset. The
columns `check (Claude)` and `suggested include / code` come from `scripts/flag_fulltext.py`, a venue-list rule and
a list of duplicate records; `build_corpus.py` excludes a record whose suggestion starts with `no`.

Contributions of works that were already in the earlier dataset keep the codes of the earlier pipeline, whose
use of model assistance is described in `code/README.md`. The scripts in this directory were written with an AI
assistant (Claude).

## Recomputing

```bash
bash code/final/recompute.sh
```

lays `data/` over a copy of `code/rebuild` in `code/final/work/` and runs, in order:

| Script | Output |
|---|---|
| `scripts/term_filters.py` | Phase 2 and Phase 3 counts with the original and the extended title terms (Figure 1). |
| `code/rebuild/gen_rq4.py` | `rq4_basis.tex`, `rq4_evidence.tex`, `rq4_preservation.tex` (Section 6). |
| `scripts/sensitivity_groups.py` | `sensitivity.tex`, `form_evidence.tex`, `stats_sens.tex`: the included corpus and three groups of coded works outside it (Tables 7 and 9). |
| `scripts/build_corpus.py` | `work/final_corpus.csv`, equal to `data/final_corpus.csv`. |
| `scripts/agreement.py` | Agreement statistics of Section 2.4. |
| `scripts/insight_counts.py` | Counts behind Sections 6 and 7. |

The outputs are identical to the files in `tables/`. The venue filter is rerun with

```bash
python3 code/final/scripts/venue_filter.py . code/final/screening/term_filter_key.csv OUT_DIR
```
