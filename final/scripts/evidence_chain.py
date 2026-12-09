"""Oracle counts of the evidence-chain table (Section 6.1): contributions per group of Tables 4 and 5 by outcome oracle.
Writes evidence_chain.csv and evidence_chain_cells.tex (N and shaded cells, in table order) to $WORK/latex/tables."""
import csv, math, os
from collections import Counter
from pathlib import Path

FINAL = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get('WORK', FINAL / 'work'))
OUT = WORK / 'latex' / 'tables'
rows = list(csv.DictReader(open(WORK / 'code' / 'rebuild' / 'contributions_all.csv', encoding='utf-8-sig')))
CODES = 'RLCSXEF'
FAMILY = {'insecure generation': 'R1 insecure generation', 'insecure-gen': 'R1 insecure generation', 'generation risk': 'R1 insecure generation',
          'membership': 'R2 privacy', 'leakage': 'R2 privacy', 'memorization': 'R2 privacy', 'privacy risk': 'R2 privacy',
          'package ecosystem': 'R3 package', 'provenance': 'R3 package'}
DEF = {'robustness defense': 'D1 input', 'input-robustness defense': 'D1 input', 'poison/backdoor defense': 'D2 training',
       'runtime-context defense': 'D3 runtime', 'generation-security defense': 'D4 secure generation', 'privacy defense': 'D5 privacy'}


def group(r):
    if r['role'] == 'attack':
        if r['lifecycle_surface'] == 'inference input':
            return {'program/binary/feature': 'A1 input program', 'prompt/comment': 'A2 input prompt', 'benchmark': 'A3 input benchmark'}[r['inference_table']]
        return {'training': 'A4 training', 'runtime context': 'A5 runtime', 'output/ecosystem': 'A6 provenance attack'}[r['lifecycle_surface']]
    if r['role'] == 'risk study':
        return FAMILY[r['family']]
    if r['role'] == 'evaluation resource':
        return 'R4 resources'
    return DEF.get(r['defense_group'], 'D6 provenance')


ORDER = ['A1 input program', 'A2 input prompt', 'A3 input benchmark', 'A4 training', 'A5 runtime', 'A6 provenance attack',
         'R1 insecure generation', 'R2 privacy', 'R3 package', 'R4 resources',
         'D1 input', 'D2 training', 'D3 runtime', 'D4 secure generation', 'D5 privacy', 'D6 provenance']
table, tex = [], []
for g in ORDER:
    rs = [r for r in rows if group(r) == g]
    c = Counter(x for r in rs for x in {y for y in r['outcome_evidence'].split('+') if y in CODES})
    n = len(rs)
    table.append([g, n] + [c[x] for x in CODES])
    share = lambda k: int(math.floor(100 * k / n + 0.5)) if k else 0
    tex.append(f'% {g}\n{n} & ' + ' & '.join(f'\\hc{{{share(c[x])}}}{{{c[x]}}}' for x in CODES))
assert sum(t[1] for t in table) == len(rows)
with open(OUT / 'evidence_chain.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['group', 'N'] + list(CODES)); w.writerows(table)
(OUT / 'evidence_chain_cells.tex').write_text('\n'.join(tex) + '\n', encoding='utf-8')
for t in table:
    print(' | '.join(map(str, t)))
