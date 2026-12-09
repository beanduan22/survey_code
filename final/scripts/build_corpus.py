"""Final corpus under the venue rule: full-text table + re-scored works + additional works."""
import csv, os, re, collections, sys
from pathlib import Path
FINAL = Path(__file__).resolve().parents[1]; ROOT = FINAL.parents[1]; WORK = Path(os.environ.get('WORK', FINAL / 'work'))
csv.field_size_limit(10**9)
ld = lambda p, d=',': list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter=d))
R = ld(FINAL / 'fulltext' / 'fulltext_assessment.csv')
for r in R:
    if r['fulltext_id'] == 'F072': r['key'] = 'li2022ropgen'
F = {r['fulltext_id']: r for r in R}
RS = ld(FINAL / 'fulltext' / 'rescored.csv')
AD = ld(FINAL / 'fulltext' / 'additional_works.csv')
NEW = ld(FINAL / 'fulltext' / 'newly_coded_works.csv')
C = str(ROOT / 'code' / 'rebuild')
old = ld(f'{C}/contributions_all.csv'); ov = {r['rid']: r['form'] for r in ld(f'{C}/system_form.tsv', '\t')}
def form(r):
    if r['rid'] in ov: d = ov[r['rid']]
    else:
        mt, i = r['model_type'].lower(), r['interface']
        d = 'exec_agent' if (i == 'AGT' or 'agent' in mt) else 'llm' if ('llm' in mt or mt.startswith('generative code') or 'text-to-sql' in mt or (i == 'GEN' and 'seq2seq' not in mt and 'discrimin' not in mt)) else 'task'
    return 'exec' if d.startswith('exec') else d
works = collections.OrderedDict()   # id -> dict(source, key, fid, title)
for r in R:
    if r['include (yes / no)'].strip() == 'yes' and not r['suggested include / code'].startswith('no'):
        works[r['fulltext_id']] = dict(src='full text', key=r['key'], title=r['title'], venue=r['published venue'])
merged = [('F349', 'F500', 'arXiv title of ACW, published in TSE as F500 (li2024acw)')]
works.pop('F349')
for r in RS:
    if r['include (yes / no)'].strip() != 'yes': continue
    if r['fulltext_id'] == 'F164': merged.append(('F164', 'F007', 'journal extension of CoSec (CoSec+)')); continue
    works[r['fulltext_id']] = dict(src='re-scored', key=F[r['fulltext_id']]['key'], title=r['title'], venue=r['published venue'])
fixed = []
for r in AD:
    if r['include (yes / no)'].strip() != 'yes': continue
    if r['citation_key'] == 'nguyen2024gptsniffer': fixed.append((r['citation_key'], 'JSS is not on the venue list: E10')); continue
    works['K:' + r['citation_key']] = dict(src=r['source'].split(' (')[0], key=r['citation_key'], title=r['title'], venue=r['published venue'])
print("works:", len(works), dict(collections.Counter(w['src'] for w in works.values())))
print("merged:", merged, "| corrected:", fixed)
newids = {r['fulltext_id'] for r in NEW}
unc = [(i, w['title'][:70]) for i, w in works.items() if not w['key'] and i not in newids]
print("works without codes:", len(unc)); [print("   ", u) for u in unc]
keys = [w['key'] for w in works.values() if w['key']]; assert len(keys) == len(set(keys)), [k for k, v in collections.Counter(keys).items() if v > 1]
rows = []
for r in old:
    if r['citation_key'] in set(keys):
        rows.append(dict(work=r['citation_key'], role=r['role'], entry=r['lifecycle_surface'], form=form(r), pres=r['preservation_support'], out=r['outcome_evidence'], adaptive=r['adaptive'].strip().lower() == 'yes', family=r['family'], year=r['year'], src='earlier coding'))
for r in NEW:
    if r['fulltext_id'] in works:
        rows.append(dict(work=r['fulltext_id'], role=r['role'], entry=r['entry_point'], form={'exec_agent': 'exec'}.get(r['system_form'], r['system_form']), pres=r['preservation_support'], out=r['outcome_evidence'], adaptive=r['adaptive_level'] == 'yes', family='', year='', src='new coding'))
print("contributions:", len(rows), dict(collections.Counter(r['src'] for r in rows)), "| coded works:", len({r['work'] for r in rows}))
with open(WORK / 'final_corpus.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['id', 'source', 'citation_key (earlier dataset)', 'title', 'published venue', 'coded'])
    cw = {r['work'] for r in rows}
    for i, x in works.items(): w.writerow([i, x['src'], x['key'], x['title'], x['venue'], 'yes' if (x['key'] or i) in cw else 'no'])

# Phase 6 exclusions by reason (Figure 2): the 596 full-text records and the 14 QGS works not returned by the search
def reason(code):
    code = code.strip()
    if code.startswith('E2'): return 'E2'
    if code in ('QAC1', 'QAC2', 'QAC3', 'QAC4'): return 'gates'
    if code == 'QAC<80%': return 'below threshold'
    return code
RSD = {r['fulltext_id']: r for r in RS}
ex = collections.Counter(); passed = 0
for r in R:
    sug = r['suggested include / code'].strip()
    if r['fulltext_id'] in RSD:
        ok = RSD[r['fulltext_id']]['include (yes / no)'].strip() == 'yes'; code = 'QAC<80%'
    else:
        ok = r['include (yes / no)'].strip() == 'yes' and not sug.startswith('no'); code = sug.split('/')[-1] if sug.startswith('no') else r['exclusion code']
    if ok and r['fulltext_id'] not in ('F349', 'F164'): passed += 1
    else: ex[reason(code if not ok else 'E2')] += 1
for r in AD:
    if not r['source'].startswith('manual search'): continue
    if r['include (yes / no)'].strip() == 'yes' and r['citation_key'] != 'nguyen2024gptsniffer': passed += 1
    else: ex[reason('E10' if r['citation_key'] == 'nguyen2024gptsniffer' else r['exclusion code'])] += 1
print("Phase 6: passed", passed, "| excluded", sum(ex.values()), dict(ex))
