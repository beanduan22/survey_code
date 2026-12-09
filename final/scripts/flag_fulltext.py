import csv, re, sys, collections
csv.field_size_limit(10**9)
R = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig', newline='')))
OFF = re.compile(r"COLING|Computer Security Applications Conference|ACSAC|Evaluation (and|&) Assessment in Software Engineering|EASE|Software Reliability Engineering|ISSRE|Software Maintenance and Evolution|ICSME|Software Analysis, Evolution and Reengineering|SANER|European Chapter of the Association|EACL|European Conference on Artificial Intelligence|ECAI|Asia Conference on Computer and Communications|AsiaCCS|Transactions on Reliability|Mining Software Repositories|MSR|European Symposium on Security and Privacy|EuroS", re.I)
DUP = {  # duplicate -> kept record, reason
 'F501': ('F128', 'same paper (arXiv version of the TOSEM 2025 article)'),
 'F420': ('F278', 'same paper (arXiv title of LiCoEval, ICSE 2025)'),
 'F290': ('F443', 'same paper (arXiv title of "Unveiling Memorization in Code Models", ICSE 2024)'),
 'F427': ('F259', 'same paper (arXiv title of EliBadCode, FSE 2025)'),
 'F592': ('F305', 'same paper (arXiv title of CODA, ASE 2023)'),
 'F566': ('F286', 'same paper (arXiv v1 title of SVEN, CCS 2023)'),
 'F273': ('F380', 'same paper (arXiv title of the FSE 2024 article)'),
 'F433': ('F142', 'journal extension of KillBadCode (ICSE 2025); merge if authors and method match'),
 'F558': ('F334', 'likely journal extension of BADCODE (HiBadCode); merge if authors and method match'),
 'F399': ('F401', 'earlier title of "Asleep at the Keyboard?" (S&P 2022); code E2 instead of E6'),
}
ACK = ('arXiv comment', 'Semantic Scholar')
out, cnt = [], collections.Counter()
for r in R:
    f, sug = [], ''
    inc = r['include (yes / no)'].strip() == 'yes'
    if r['on the venue list (yes / no)'].strip() == 'yes' and OFF.search(r['published venue']):
        f.append('venue not on the list (not CCF-A, not ICORE2026 A*)'); sug = 'no / E10' if inc or r['exclusion code'].startswith('QAC') else r['exclusion code']
        if inc: cnt['off-list included'] += 1
    if r['fulltext_id'] in DUP:
        k, why = DUP[r['fulltext_id']]; f.append(f'duplicate of {k}: {why}'); sug = f'no / E2 (duplicate_of {k})'
        if inc: cnt['duplicate included'] += 1
    if r['exclusion code'] == 'E6' and r['on the venue list (yes / no)'].strip() == 'no' and not r['published venue'].startswith('未找到') and r['fulltext_id'] not in DUP:
        f.append('published, but at a venue not on the list: E10, not E6'); sug = 'no / E10'; cnt['E6->E10'] += 1
    if inc and r['published venue'].startswith(ACK) or (inc and 'Semantic Scholar' in r['published venue']):
        f.append('evidence is an author note or index entry: add the publisher page, DBLP entry, or accepted-papers list'); cnt['weak evidence'] += 1
    if inc and not r['evidence (DOI or URL)'].strip():
        f.append('evidence missing: add the USENIX paper page'); cnt['no evidence'] += 1
    if inc and re.search(r'D&B', r['published venue']): f.append('NeurIPS Datasets and Benchmarks track: decide whether it counts as main track')
    out.append(dict(r, **{'check (flag_fulltext.py)': '; '.join(f), 'suggested include / code': sug}))
inc_after = [o for o in out if o['include (yes / no)'].strip() == 'yes' and not o['suggested include / code'].startswith('no')]
print(dict(cnt)); print('included now:', sum(o['include (yes / no)'].strip() == 'yes' for o in out), '| after suggested changes:', len(inc_after))
with open(sys.argv[2], 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print('flagged rows:', sum(bool(o['check (flag_fulltext.py)']) for o in out))
