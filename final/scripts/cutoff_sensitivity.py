"""Headline counts at other quality thresholds (Section 8, Table 10).

The quality score is the sum of QAC5-QAC10, each recorded as -1/0/1 in the sheets and counted as 0/1/2 points.
The pool is the 181 included works (scores 10-12) and the 25 works below the threshold (scores 6-9); a threshold
keeps the pool's works with at least that score. Works below the threshold enter only if they were coded (20 of
25). The last row drops QAC9 and QAC10 and applies the same 80% rule to the remaining 8 points (at least 7).
Writes cutoff_sensitivity.csv and cutoff_sensitivity_rows.tex to $WORK/latex/tables."""
import csv, collections, glob, os, sys
from pathlib import Path

FINAL = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get('WORK', FINAL / 'work'))
REB = WORK / 'code' / 'rebuild'
sys.path.insert(0, str(REB))
import forms, sensitivity as S  # noqa: E402

OUT = WORK / 'latex' / 'tables'
ld = lambda p, d=',': list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter=d))
R = ld(FINAL / 'fulltext' / 'fulltext_assessment.csv'); FT = {r['fulltext_id']: r for r in R}
RS = {r['fulltext_id']: r for r in ld(FINAL / 'fulltext' / 'rescored.csv')}
Q = ld(FINAL / 'fulltext' / 'qgs_not_returned.csv')
AD = {r['citation_key']: r for r in ld(FINAL / 'fulltext' / 'additional_works.csv')}
FC = ld(FINAL / 'data' / 'final_corpus.csv')
INC = ld(REB / 'contributions_all.csv'); ALL = ld(REB / 'contributions_qac.csv')
KEY = {k['cand_id']: k['screen_id'] for k in ld(FINAL / 'screening' / 'screening_key.csv')}
for p in sorted(glob.glob(str(FINAL / 'screening' / 'screening_extension_*.csv'))):
    for r in ld(p):
        KEY.setdefault(r['cand_id'], r['screen_id'])
QS = ['QAC5', 'QAC6', 'QAC7', 'QAC8', 'QAC9', 'QAC10']


def points(r):
    v = [str(r.get(c, '')).strip() for c in QS]
    return None if '' in v else [int(x) + 1 for x in v]


# included works -> scores
by_key = {r['citation_key (earlier dataset)']: r for r in FC if r['citation_key (earlier dataset)']}
by_id = {r['id']: r for r in FC}
by_title = {r['title_id']: r['fulltext_id'] for r in R if r['title_id']}


def work_id(r):
    if r['citation_key'] in by_key: return by_key[r['citation_key']]['id']
    if r['qid'] in by_id: return r['qid']
    for k in (r['qid'], KEY.get(r['qid'], '')):
        if by_title.get(k) in by_id: return by_title[k]
    raise KeyError(r['citation_key'])


score = {}
for r in INC:
    k = r['citation_key']
    if k in score: continue
    w = by_id[work_id(r)]
    src = {'full text': lambda: FT[w['id']], 're-scored': lambda: RS[w['id']]}.get(w['source'], lambda: AD[w['citation_key (earlier dataset)']])()
    score[k] = points(src)
assert len(score) == 181 and all(s and sum(s) >= 10 for s in score.values())


# works below the threshold (Phase 6), their scores and coded rows
def final(r, inc, code):
    sug = (r.get('suggested include / code') or '').strip()
    if sug.startswith('no'): return sug.split('/')[-1].strip()
    if sug.startswith('yes'): return 'yes'
    return 'yes' if inc == 'yes' else code


below = []
for r in R:
    inc, code, s = r['include (yes / no)'].strip(), r['exclusion code'].strip(), points(r)
    if r['fulltext_id'] in RS:
        inc = RS[r['fulltext_id']]['include (yes / no)'].strip(); code = '' if inc == 'yes' else 'QAC<80%'; s = points(RS[r['fulltext_id']])
    if final(r, inc, code) == 'QAC<80%': below.append((r, s))
for r in Q:
    if r['include (yes / no)'].strip() != 'yes' and r['exclusion code'].strip() == 'QAC<80%': below.append((r, points(r)))
assert len(below) == 25
outside = [r for r in ALL if r['citation_key'] not in score]
rows_by_title, rows_by_key = collections.defaultdict(list), collections.defaultdict(list)
for r in outside:
    rows_by_title[KEY.get(r['qid'], '')].append(r); rows_by_key[r['citation_key']].append(r)
pool, uncoded = list(INC), []
for r, s in below:
    # a work is linked through its screening identifier or, for works of the earlier dataset, its citation key
    rs = rows_by_title.get(r['title_id'], []) or rows_by_key.get(r.get('key', ''), [])
    if not rs: uncoded.append((r['fulltext_id'], sum(s))); continue
    for x in rs: score.setdefault(x['citation_key'], s)
    pool += rs
print('works below the threshold:', len(below), '| not coded:', uncoded)


def measure(rows):
    d = S.measure(rows)
    pres = [r for r in rows if r['preservation_support'] not in ('', '--', 'NR')]
    return [d['works'], (d['formAgentE'], d['formAgent']), (d['formLlmE'], d['formLlm']), (d['formTaskE'], d['formTask']),
            (sum('T' in r['preservation_support'] for r in pres), len(pres)), (d['agDefAdapt'], d['agDef'])]


cases = [(f'{t} of 12' + (' (used)' if t == 10 else ''), lambda r, t=t: sum(score[r['citation_key']]) >= t) for t in (8, 9, 10, 11, 12)]
cases.append(('7 of 8, without QAC9--10', lambda r: sum(score[r['citation_key']][:4]) >= 7))
cell = lambda a, b: f'{a}/{b} ({round(100 * a / b)}\\%)' if a else f'0/{b}'
csv_rows, tex = [], []
for name, keep in cases:
    sel = [r for r in pool if keep(r)]
    m = measure(sel)
    d = S.measure(sel)  # security effects among contributions that run model output (X), by system form
    mx = [(d['formAgentE'], d['formAgentX']), (d['formLlmE'], d['formLlmX']), (d['formTaskE'], d['formTaskX'])]
    csv_rows.append([name, m[0]] + [f'{a}/{b}' for a, b in m[1:] + mx])
    tex.append(' & '.join([name, str(m[0])] + [cell(a, b) for a, b in m[1:]]) + ' \\\\')
with open(OUT / 'cutoff_sensitivity.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['threshold', 'works', 'E_code_executing', 'E_code_llm', 'E_task_specific', 'T_among_preservation', 'adaptive_among_defenses_vs_attacks',
                'E_code_executing_among_X', 'E_code_llm_among_X', 'E_task_specific_among_X'])
    w.writerows(csv_rows)
(OUT / 'cutoff_sensitivity_rows.tex').write_text('\n'.join(tex) + '\n', encoding='utf-8')
print('\n'.join(tex))
