# PRISMA 2020 checklist

Where each item of the PRISMA 2020 statement (Page et al., BMJ 2021) is reported in the manuscript. "Package" refers
to this repository; `README.md` describes its files.

| # | Item | Where reported |
|---|---|---|
| 1 | Title | Title ("Systematic Literature Review"). |
| 2 | Abstract | Abstract: background, objective, eligibility (period and venues), corpus size, coded items, main results. |
| 3 | Rationale | Section 1; related surveys in Table 1. |
| 4 | Objectives | Section 2.1 (RQ1 to RQ4). |
| 5 | Eligibility criteria | Section 2.3 (inclusion and exclusion criteria, quality criteria); grouping for the syntheses in Section 3 and Tables 4 and 5. |
| 6 | Information sources | Section 2.2 (OpenAlex, arXiv, Semantic Scholar, searched on 20 October 2026; backward and forward snowballing). |
| 7 | Search strategy | Table 2 (strings, Boolean structure, fields); Section 2.3 (title-term and venue filters); package `search/`, `final/scripts/term_filters.py`. |
| 8 | Selection process | Section 2.3: two independent screenings of titles and abstracts with agreement statistics; full-text assessment; automated title-term and venue filters (package `final/screening/`). |
| 9 | Data collection process | Section 2.4: coding against the full text with a locator for every field; second-coder sample and re-check of the codes the insights rest on; adaptive evaluation coded by both authors for all defenses. |
| 10a | Data items: outcomes | Section 2.4: outcome oracle (R, L, C, S, X, E, F), preservation support, adaptive evaluation. |
| 10b | Data items: other variables | Section 2.4: role, entry point, system form, transfer where reported; package `final/data/contributions_all.csv`. |
| 11 | Study risk of bias assessment | Section 2.3: quality criteria QAC1 to QAC10, scored on full text, with a full-text check of every work below the threshold; re-scored records and score changes in package `final/fulltext/` (`rescored.csv`, `score_changes.csv`). |
| 12 | Effect measures | Counts and proportions of coded contributions, with 95% Wilson intervals in Table 9; no effect sizes are pooled (Section 8, Measurement). |
| 13a | Synthesis: eligibility for each synthesis | Sections 3 to 5: each contribution enters the group of its role and entry point (Tables 4 and 5). |
| 13b | Synthesis: data preparation | Section 2.4 (unit of analysis, multi-label oracle codes); package `final/recompute.sh`. |
| 13c | Synthesis: tabulation and display | Figure 1, Tables 4 to 7, Figure 3. |
| 13d | Synthesis: methods | Descriptive counts over the coded fields with a narrative synthesis per group (Sections 3 to 5); evidence chain per group (Section 6.1, Table 6). |
| 13e | Synthesis: heterogeneity | Comparison by system form and entry point (Sections 3 and 6.2, Table 7). |
| 13f | Synthesis: sensitivity analyses | Section 8: groups outside the corpus (Table 9) and quality thresholds (Table 10). |
| 14 | Reporting bias assessment | Section 8: venue and preprint groups compared with the corpus (Table 9). |
| 15 | Certainty assessment | No formal grading; robustness of each headline count is examined with the sensitivity analyses of Section 8. |
| 16a | Study selection | Figure 2 (counts at every step); Section 2.3. |
| 16b | Excluded studies | Section 8 and Table 9 (works at other venues, preprints, other removals); full-text exclusions with reasons in package `final/fulltext/fulltext_assessment.csv`. |
| 17 | Study characteristics | Tables 4 and 5 (works per group); Figure 3 (years and venues); package `final/data/`. |
| 18 | Risk of bias in studies | Quality score of every assessed work in package `final/fulltext/`. |
| 19 | Results of individual studies | Sections 4 and 5; per-contribution findings and locators in package `final/data/contributions_all.csv`. |
| 20a | Results of syntheses: characteristics | Sections 6.1 to 6.4. |
| 20b | Results of syntheses: statistical results | Tables 6 and 7; Section 6. |
| 20c | Results of syntheses: heterogeneity | Section 6.1 and Table 6 (groups of attacks, risk studies, and defenses); Section 6.2 and Table 7 (system forms). |
| 20d | Results of syntheses: sensitivity | Section 8, Tables 9 and 10. |
| 21 | Reporting biases | Section 8. |
| 22 | Certainty of evidence | Section 7 states the works behind each insight; Section 8 repeats the headline counts under each sensitivity analysis. |
| 23a | Discussion: interpretation | Section 7. |
| 23b | Discussion: limitations of the evidence | Sections 6 and 7. |
| 23c | Discussion: limitations of the review | Section 8. |
| 23d | Discussion: implications | Section 7 (challenges, opportunities, roadmap). |
| 24a | Registration | The review was not registered. |
| 24b | Protocol | No protocol was published before the review; Section 2 and the package give the criteria, quality rubric, and codebook. |
| 24c | Amendments | Section 2.3: venue criterion E10 added after a first inclusion (snowballing paragraph). The title terms added after a first run, the re-scoring of the works below the quality threshold, and two later score changes are recorded in the package (`README.md`, `final/fulltext/`). |
| 25 | Support | Front matter of the manuscript, with the author information. |
| 26 | Competing interests | Front matter of the manuscript, with the author information. |
| 27 | Availability of data, code, and materials | Section 2 (footnote with the repository URL); this package holds the search strings and scripts, the merged search records, screening and full-text sheets, quality scores, coding sheets, data, and scripts. |
