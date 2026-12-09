import csv, os, re, sys, collections
from pathlib import Path
FINAL = Path(__file__).resolve().parents[1]; ROOT = FINAL.parents[1]; WORK = Path(os.environ.get('WORK', FINAL / 'work'))
csv.field_size_limit(10**9)
C = str(ROOT / 'code'); NOW = str(FINAL / 'data' / 'contributions_all.csv')
CHK = {'f728a7d1': 'coding_sample.csv', '681478d1': 'critical_codes_recheck.csv', '3d3d6bad': 'system_form_check.tsv', '4b673cd9': 'defense_origin_check.tsv'}
ld = lambda p, d=',': list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter=d)); up = lambda p: FINAL / 'checks' / CHK[p]
cur = {r['rid'] for r in ld(NOW)}; curk = {r['citation_key'] for r in ld(NOW)}
allc = ld(f'{C}/per_study/all_contributions.csv'); full = ld(f'{C}/rebuild/contributions_all.csv'); idx = collections.defaultdict(list)
for r in full: idx[(r['citation_key'], r['short_name'], r['role'])].append(r)
prow = lambda cid: idx[(lambda a: (a['citation_key'], a['short_name'], a['role']))(allc[int(cid[1:]) - 1])][0]
def kap(p):
    n = len(p)
    if not n: return None
    po = sum(a == b for a, b in p) / n; ca = collections.Counter(a for a, _ in p); cb = collections.Counter(b for _, b in p)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (1.0 if po == 1 else (po - pe) / (1 - pe) if pe < 1 else float('nan')), sum(a == b for a, b in p), n
norm_p = lambda v: '--' if v.strip() in ('', '--', '-') else '+'.join(sorted(v.strip().split('+'))); yes = lambda v: v.strip().lower() == 'yes'; hasc = lambda v, c: c in v.strip().split('+')
rl_only = lambda v: (lambda c: bool(c) and c <= {'R', 'L'})(set(re.sub(r'[^A-Z]', '', v)))
org = lambda r: 'earlier' if r['origin'] == 'existing' else 'added'; ep = lambda role, s: 'defense' if role == 'defense' else s
S = [(s, prow(s['cid'])) for s in ld(up('f728a7d1'))]; S = [(s, p) for s, p in S if p['rid'] in cur]
print("sample rows in the final corpus:", len(S), dict(collections.Counter(org(p) for _, p in S)))
res = {}
F = {"role": lambda s, p: (p['role'], s['role']), "entry": lambda s, p: (ep(p['role'], p['lifecycle_surface']), ep(s['role'], s['lifecycle_surface'])),
     "pres": lambda s, p: (norm_p(p['preservation_support']), norm_p(s['preservation_support'])), "X": lambda s, p: (hasc(p['outcome_evidence'], 'X'), hasc(s['outcome_evidence'], 'X')),
     "R": lambda s, p: (hasc(p['outcome_evidence'], 'R'), hasc(s['outcome_evidence'], 'R')), "L": lambda s, p: (hasc(p['outcome_evidence'], 'L'), hasc(s['outcome_evidence'], 'L')),
     "R or L only": lambda s, p: (rl_only(p['outcome_evidence']), rl_only(s['outcome_evidence']))}
for n, f in F.items():
    res[n] = [kap([f(s, p) for s, p in S if o is None or org(p) == o]) for o in ('earlier', 'added', None)]; print(n, res[n])
res['n'] = [sum(org(p) == 'earlier' for _, p in S), sum(org(p) == 'added' for _, p in S), len(S)]
crit = [(x, prow(x['cid'])) for x in ld(up('681478d1'))]; crit = [(x, p) for x, p in crit if p['rid'] in cur]
cor = lambda x, k: (re.search(k + r'=([^;]+)', x['corrected_value']) or [None, x[k]])[1].strip() if re.search(k + r'=([^;]+)', x['corrected_value']) else x[k]
print("critical rows in the final corpus:", len(crit), dict(collections.Counter(org(p) for _, p in crit)))
# first codes are the codes in the final data (equal to the sheet's codes for all works of the 174-work version)
CUR = {r['rid']: r for r in ld(NOW)}
for n, f in {"E": lambda x, p: (hasc(CUR[p['rid']]['outcome_evidence'], 'E'), hasc(cor(x, 'outcome_evidence'), 'E'))}.items():
    res[n] = [kap([f(x, p) for x, p in crit if o is None or org(p) == o]) for o in ('earlier', 'added', None)]; print(n, res[n])
res['ncrit'] = [sum(org(p) == 'earlier' for _, p in crit), sum(org(p) == 'added' for _, p in crit), len(crit)]
sf = [r for r in ld(up('3d3d6bad'), '\t') if r['rid'] in cur]; do = [r for r in ld(up('4b673cd9'), '\t') if r['rid'] in cur]
res['sf'] = (sum(r['verdict(ok/fix)'].strip() == 'ok' for r in sf), len(sf)); res['do'] = (sum(r['verdict(ok/fix)'].strip() == 'ok' for r in do), len(do)); print("system form", res['sf'], "defense origin", res['do'])
# critical set in the final data: how many contributions carry E, T, adaptive, or a code-executing form
sys.path.insert(0, str(WORK / 'code' / 'rebuild')); from forms import form
now = ld(NOW)
critnow = [r for r in now if hasc(r['outcome_evidence'], 'E') or hasc(r['preservation_support'], 'T') or yes(r['adaptive']) or form(r) == 'agent']
print("contributions with E, T, adaptive, or code-executing in the final data:", len(critnow), "| of them re-checked:", sum(r['rid'] in {p['rid'] for _, p in crit} for r in critnow), "| new rows among them:", sum(r['origin'] == 'new' and r['rid'].startswith('F:') for r in critnow))
print("adaptive defenses in final data:", [(r['citation_key'], r['short_name'][:25]) for r in now if r['role'] == 'defense' and yes(r['adaptive'])])
# adaptive evaluation: both authors coded all defenses independently (checks/adaptive_coding.csv); 'final' holds the codes they agreed on
AC = ld(FINAL / 'checks' / 'adaptive_coding.csv'); assert {r['rid'] for r in AC} == {r['rid'] for r in now if r['role'] == 'defense'}
AGD = {'robustness defense', 'input-robustness defense', 'poison/backdoor defense', 'runtime-context defense'}
print("adaptive evaluation, two authors, all defenses:", kap([(r['first_author'], r['second_author']) for r in AC]),
      "| defenses against attacks:", kap([(r['first_author'], r['second_author']) for r in AC if r['defense_group'] in AGD]),
      "| final codes that differ from either coder or settle a disagreement:", [(r['short_name'], r['final']) for r in AC if not (r['first_author'] == r['second_author'] == r['final'])])
assert all(CUR[r['rid']]['adaptive'] == r['final'] for r in AC)
