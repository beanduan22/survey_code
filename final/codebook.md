# Final contribution codebook

The unit of analysis is an evaluated contribution. A work can have more than one contribution when it evaluates distinct roles, entry points, or methods. The authoritative rows are in `data/contributions_all.csv`.

## Roles and system forms

- `attack`: an intervention intended to induce a failure, including fixed collections of malicious requests.
- `risk study`: a measurement of insecure output, training-data exposure, or an ecosystem property without an adversary writing to the evaluated system.
- `defense`: an evaluated prevention, detection, or mitigation.
- `evaluation resource`: a benchmark reporting both functionality and security.

The system forms are task-specific code models, code LLMs, and code-executing systems (coding agents or LLM-integrated applications that run model-generated code, commands, or queries). `data/system_form.tsv` supplies the form of each contribution.

## Outcome evidence

Codes can co-occur. The `outcome_evidence` field uses:

- `R`: a model or task metric.
- `L`: lexical or statistical matching, or human or LLM judgment.
- `C`: parsing or compilation.
- `S`: static analysis.
- `X`: execution or tests.
- `E`: a demonstrated security effect, such as an unauthorized state change or exfiltration.
- `F`: a formal guarantee on an outcome property.

## Behavior preservation

The `preservation_support` field applies when a contribution transforms a program and relies on task-relevant behavior remaining unchanged:

- `A`: a transformation rule or construction argument.
- `T`: paired tests of original and transformed programs on shared inputs.
- `F`: a formal equivalence argument. The manuscript denotes this preservation code by `P` to distinguish it from outcome-oracle `F`.
- `U`: a premise that does not cover the full transformation family.
- `--`: no coded preservation-dependent program transformation.

An `A` or `T` code does not assert equivalence on all possible inputs. Parsing or compilation alone does not establish preservation.

## Adaptive evaluation

For defenses, `adaptive=yes` means the evaluated attack was designed or tuned with knowledge of that defense. Fixed published attacks against a hardened model are `no`. The final defense codes were agreed by both authors and are recorded in `checks/adaptive_coding.csv`.
