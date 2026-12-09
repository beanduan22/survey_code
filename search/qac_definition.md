# Quality assessment criteria (QAC)

Modelled on Hou et al. (TOSEM, 10.1145/3695988), Table 3. Each criterion is scored
1 (yes), 0 (partly / unclear), -1 (no). QAC1-QAC3 are gates: a -1 on any gate
excludes the paper regardless of total. A paper is retained when it passes all
gates and its total over QAC1-QAC10 is >= 6 (provisional; to be confirmed against
the existing 148-work corpus, which should pass at a rate near 100%).

| ID | Question | 1 | 0 | -1 |
|----|----------|---|---|----|
| QAC1 (gate) | Is the subject a learned model of code, a code generator, or an agent that writes or runs code? | yes | model used on code only as one of many domains, code results reported | no code-specific results |
| QAC2 (gate) | Does the paper study an attack, a defense, a security/privacy/IP property, or a security measurement of such a system? | yes | security is a secondary RQ | no security question (accuracy, OOD, contamination, quality only) |
| QAC3 (gate) | Is it a primary study with its own empirical or formal evaluation? | yes | small or preliminary evaluation (poster, short, demo with numbers) | survey, SoK, position, auto-generated synthesis, no evaluation |
| QAC4 | Venue | CCF-A/B, CORE A*/A, or TOSEM/TSE/EMSE/TDSC/TIFS/TOPS-tier journal | other peer-reviewed venue, or arXiv preprint with >= 1 year and visible community uptake | grey repository only (SSRN, Zenodo, Figshare, Research Square, OSF) or predatory/mismatched-scope venue |
| QAC5 | Is the threat model or research motivation stated? | explicit attacker/defender capabilities or RQ | implicit | absent |
| QAC6 | Is the method or measurement procedure described well enough to reimplement? | yes | partly | no |
| QAC7 | Is the experimental setup adequate (models, datasets, baselines, metrics named)? | yes, with baselines | named but no baselines or single model | not reported |
| QAC8 | Are findings stated clearly and supported by the reported results? | yes | partly | claims exceed evidence |
| QAC9 | Are limitations or threats to validity discussed? | dedicated section | mentioned | absent |
| QAC10 | Is an artifact (code, data, prompts) available? | public link that resolves | promised / on request | none |

Scoring sources:
- QAC1-QAC3 were first applied at abstract level (`screening/abstract_decisions.tsv`: X1 ~ QAC1/QAC2 fail, X4 ~ QAC3 fail) and are re-checked on full text.
- QAC4 is scored from metadata (`scripts/qac_meta.py`).
- QAC5-QAC10 need full text.

## Clarifications (added after pilot qb_01, 2026-10-20)
- QAC2 = 1 for adversarial or worst-case perturbation robustness of code models and
  NL->code generators even without explicit security framing (scope rule from screening);
  natural variation without an adversary (OOD, schema/version drift) = 0.
- QAC2: package/dependency hallucination framed as supply-chain risk (slopsquatting) = 1;
  library/API feature hallucination with no security analysis = -1.
- QAC2: AI-generated code detection, attribution and watermarking = 1 (provenance/IP
  property). QAC1 = 1 if code-specific, 0 if code is one of several domains with code results.
- QAC2: a learned vulnerability detector evaluated only for accuracy = -1; = 1 if robustness
  to attacks/transformations or a poisoning/backdoor property is evaluated.
- QAC4: for any row, if the paper text or DBLP shows acceptance at a top-tier venue, score 1
  and record it in venue_found, even if the prefilled value is 0.
- abstract_only rows may earn QAC7/QAC8 = 1 only from concrete numbers and named
  baselines/models in the abstract; QAC6/QAC9 stay 0. Keeps with ft_status=abstract_only
  are flagged for manual spot-check.
- QAC4 = -1 (grey repository only, or predatory/mismatched-scope venue) excludes the paper like a gate
  failure (lead decision, browser-retrieval pass 2026-10-21). Grey-repository-only items were already
  removed before full-text scoring; this applies the same rule to predatory venues found later.
