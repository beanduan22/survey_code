# Quality assessment criteria (QAC)

All criteria are applied on full text.

## Gates (a work failing any gate is excluded)

| ID | Criterion |
|----|-----------|
| QAC1 | The subject is a neural code system and the results are specific to code. |
| QAC2 | A security, privacy, or provenance property is evaluated. |
| QAC3 | The work is a primary study with its own evaluation. |
| QAC4 | The work appeared in the main track of a listed venue (CCF class A, 7th edition, or ICORE2026 A*). |

## Quality score (each scored 0, 1, or 2; maximum 12)

| ID | Question | 2 | 1 | 0 |
|----|----------|---|---|---|
| QAC5 | Is the threat model or research motivation stated? | explicit attacker/defender capabilities or RQ | implicit | absent |
| QAC6 | Is the method described well enough to reimplement? | yes | partly | no |
| QAC7 | Is the experimental setup adequate (models, datasets, baselines, metrics named)? | yes, with baselines | named but no baselines or single model | not reported |
| QAC8 | Are findings supported by the reported results? | yes | partly | claims exceed evidence |
| QAC9 | Are limitations or threats to validity discussed? | dedicated section | mentioned | absent |
| QAC10 | Is an artifact (code, data, prompts) available? | public link that resolves | promised / on request | none |

A work is included when it passes all four gates and scores at least 10 of 12.

The sheets in `final/fulltext/` record QAC5–QAC10 as -1, 0, or 1; add 1 to each to obtain the points above.

## Scope clarifications for QAC2

- Adversarial or worst-case robustness of code models and code generators counts even without explicit security framing; natural variation without an adversary does not.
- Package hallucination framed as a supply-chain risk counts; library or API hallucination with no security analysis does not.
- Detection, attribution, and watermarking of AI-generated code count as provenance properties.
- A learned vulnerability detector evaluated only for accuracy does not count; it counts if robustness to attacks or transformations, or a poisoning or backdoor property, is evaluated.
