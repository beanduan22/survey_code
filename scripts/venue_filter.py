"""Phase 2c: venue filter applied after the two term filters, and the title-screening sheet.

A record stays when its venue is on the venue list (class A of the CCF list, 7th edition, 2026, or
rank A* in ICORE2026; main track) or when the record does not show where the work was published
(preprints, records without a venue, repository labels). Records at any other venue, in gray
repositories, and in side tracks are removed.

Usage: python3 venue_filter.py REPO code/final/screening/term_filter_key.csv OUT_DIR [--seed 20261128] [--sample 0.10]
"""
import csv, gzip, collections, re, sys, random, json
csv.field_size_limit(10**9)
REPO, KEY, OUT = sys.argv[1:4]
opt = dict(zip(sys.argv[4::2], sys.argv[5::2])); SEED = int(opt.get('--seed', 20261128)); SHARE = float(opt.get('--sample', 0.10))
R = {r['cand_id']: r for r in csv.DictReader(gzip.open(f'{REPO}/code/search/screen_auto.csv.gz', 'rt', encoding='utf-8'))}
K = list(csv.DictReader(open(KEY, encoding='utf-8-sig')))
S = [dict(R[k['cand_id']], **k) for k in K]

GRAY = re.compile(r"zenodo|ssrn|research square|figshare|osf preprints|preprints\.org|techrxiv|authorea|qeios|easychair", re.I)
PRE = re.compile(r"\barxiv\b|openreview|^corr$", re.I)
UNKNOWN = re.compile(r"\brepository\b|repositor(y|ies) (for|of)|underline science|\bhal \(|eprints|scholarworks|valposcholar|macsphere|tubilio|d-?space|theses|\(.*universit.*\)|ebooks|digitalcommons|research portal", re.I)
SIDE = re.compile(r"companion|workshop|findings|poster|demo|doctoral|nier|new ideas|student|tutorial|\bSPW\b|-C\)|-W\)|SEIP|SEET|satellite|adjunct|extended abstracts|newsletter|software engineering notes", re.I)
LIST_CONF = re.compile("|".join([
 # software engineering, programming languages, systems
 r"international conference on software engineering(?!.*(education|knowledge|artificial intelligence, networking))", r"foundations of software engineering", r"\bESEC\b", r"\bFSE\b",
 r"proceedings of the acm on software engineering", r"international conference on automated software engineering", r"symposium on software testing and analysis",
 r"proceedings of the acm on programming languages", r"programming language design and implementation", r"principles of programming languages", r"object-oriented programming.*systems.*languages",
 r"operating systems principles|operating systems design", r"symposium on formal methods", r"computer aided verification", r"architectural support for programming languages|\bASPLOS\b",
 # security
 r"conference on computer and communications security", r"symposium on security and privacy", r"usenix security", r"network and distributed system security", r"\bEUROCRYPT\b|\bCRYPTO\b|international cryptology conference",
 # artificial intelligence, language, vision
 r"aaai conference on artificial intelligence", r"neural information processing systems", r"international conference on machine learning$|international conference on machine learning \(icml\)|\bICML\b|proceedings of machine learning research",
 r"annual meeting of the association for computational linguistics", r"international conference on learning representations", r"empirical methods in natural language processing",
 r"international joint conference on artificial intelligence", r"computer vision and pattern recognition", r"international conference on computer vision", r"european conference on computer vision",
 r"autonomous agents and multi-?agent systems", r"knowledge representation and reasoning", r"automated planning and scheduling", r"conference on learning theory", r"robotics and automation \(icra\)|\bICRA\b",
 # data, web, interaction, networks
 r"the web conference|world wide web conference|\bWWW\b", r"\bSIGMOD\b|international conference on management of data|proceedings of the acm on management of data", r"knowledge discovery and data mining",
 r"international conference on data mining", r"web search and data mining", r"very large data bases|vldb endowment", r"\bSIGIR\b", r"international conference on data engineering",
 r"human factors in computing systems", r"computer[- ]supported cooperative work and social", r"user interface software and technology", r"pervasive and ubiquitous computing",
 r"\bSIGCOMM\b(?!.*measurement)", r"\bSIGMETRICS\b", r"\bINFOCOM\b", r"\bMobiCom\b|mobile computing and networking", r"networked systems design", r"acm multimedia|international conference on multimedia \(acm mm\)",
 r"design automation conference", r"symposium on computer architecture|\bMICRO\b|high-performance computer architecture",
 # theory, systems, graphics (CCF class A)
 r"theory of computing", r"foundations of computer science", r"symposium on discrete algorithms", r"logic in computer science",
 r"european conference on computer systems|\bEuroSys\b", r"usenix annual technical conference", r"file and storage technologies", r"principles (and|&) practice of parallel programming",
 r"high performance computing, networking, storage and analysis", r"\bSIGGRAPH\b", r"ieee visualization conference|\bIEEE VIS\b", r"ieee conference on virtual reality", r"real-time systems symposium"]), re.I)
LIST_JOUR = re.compile("|".join([
 r"transactions on software engineering and methodology", r"^ieee transactions on software engineering$", r"transactions on dependable and secure computing", r"transactions on information forensics and security",
 r"transactions on programming languages and systems", r"transactions on services computing", r"transactions on knowledge and data engineering", r"pattern analysis and machine intelligence",
 r"journal of machine learning research", r"^artificial intelligence$", r"acm transactions on information systems", r"^journal of the acm", r"^proceedings of the ieee$", r"science china.? information sciences",
 r"^bioinformatics$", r"^ieee transactions on computers$", r"transactions on parallel and distributed systems", r"ieee transactions on multimedia", r"ieee transactions on image processing",
 r"visualization and computer graphics", r"acm transactions on graphics", r"transactions on mobile computing", r"transactions on networking", r"selected areas in communications", r"journal of cryptology",
 r"international journal of computer vision", r"computer-human interaction", r"human-computer studies", r"computer-aided design of integrated", r"acm transactions on computer systems", r"acm transactions on storage",
 r"^information and computation$", r"siam journal on computing", r"transactions on information theory", r"vldb journal", r"transactions on database systems"]), re.I)

def klass(r):
    v, t = r['venue'].strip(), r['type']; lv = v.lower()
    if not v: return 'venue unknown'
    if GRAY.search(v): return 'gray repository'
    if PRE.search(v) or t == 'preprint': return 'preprint'
    if UNKNOWN.search(v): return 'venue unknown'
    if SIDE.search(v): return 'side track or workshop'
    if LIST_JOUR.search(v): return 'listed journal'
    if LIST_CONF.search(v) and 'asia' not in lv and not re.search(r"european symposium on security", lv): return 'listed conference'
    return 'venue not on the list'
KEEP = ('listed conference', 'listed journal', 'preprint', 'venue unknown')
for r in S: r['k'] = klass(r)
cnt = collections.Counter(r['k'] for r in S)
keep = [r for r in S if r['k'] in KEEP]

# current corpus under the venue rule (used only in the hidden key)
def base(v):
    v = v.replace("~", " ").replace("\\&", "&"); v = re.sub(r"\s*\(.*?\)", "", v); return re.sub(r"'\d{2}\b", "", v).strip()
C_SIDE = re.compile(r"Findings|\bWS\b|Workshop|-[FCW]\b|NIER|Companion|Poster|Tool|Demo|@|PW\b|SEET|SEIP")
C_LIST = {"ICSE","FSE","ESEC/FSE","ASE","ISSTA","OOPSLA","PLDI","POPL","SOSP","OSDI","FM","CCS","S&P","USENIX Sec","USENIX Sec.","NDSS","AAAI","NeurIPS","ACL","ICML","ICLR","CVPR","ICCV","SIGMOD","KDD","SIGKDD","ICDE","SIGIR","VLDB","CHI","CSCW","UIST","WWW","PACMSE","EMNLP","IJCAI","ICDM","WSDM","AAMAS",
          "TOSEM","TSE","TOPLAS","TSC","TDSC","TDSC EA","TIFS","TPAMI","JMLR","TKDE","TOIS","TODS","TOCHI","JACM","Proc. IEEE","Bioinformatics"}
rows = list(csv.DictReader(open(f'{REPO}/code/rebuild/contributions_all.csv', encoding='utf-8-sig'))); work = {}
for r in rows: work.setdefault(r['citation_key'], r)
corpus = {k for k, r in work.items() if not C_SIDE.search(r['venue']) and base(r['venue']) in C_LIST}
norm = lambda t: re.sub(r'[^a-z0-9]', '', re.sub(r'\\[a-zA-Z]+|[{}]', '', t).lower())
bib = open(opt.get('--bib', f'{REPO}/latex/Neural_Code_Security_Survey_FINAL.bib'), encoding='utf-8').read(); tk = {}
for m in re.finditer(r'@\w+\{([^,]+),(.*?)\n\}', bib, re.S):
    t = re.search(r'\btitle\s*=\s*\{(.*)\},?\s*\n', m.group(2))
    if t and m.group(1).strip() in corpus: tk[norm(t.group(1))] = m.group(1).strip()
for r in S: r['corpus_key'] = tk.get(norm(r['title']), '')

rng = random.Random(SEED); ids = sorted(r['cand_id'] for r in keep); n = round(SHARE * len(ids))
sample = set(rng.sample(ids, n)); rest = [i for i in ids if i not in sample]; first = sorted(sample); rng.shuffle(first); rng.shuffle(rest)
order = first + rest; by = {r['cand_id']: r for r in keep}
with open(f'{OUT}/title_screening.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['screen_id', 'both authors', 'title', 'venue in the search record', 'record type', 'year', 'decision (I / X / ?)', 'exclusion code', 'note', 'screened_by', 'date'])
    for i, c in enumerate(order, 1):
        r = by[c]; w.writerow([f"T{i:04d}", 'yes' if c in sample else '', r['title'], r['venue'], r['k'], r['date'][:4], '', '', '', '', ''])
with open(f'{OUT}/KEY_do_not_open_before_screening.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['screen_id', 'cand_id', 'both_authors', 'in_qgs', 'corpus_key_under_venue_rule', 'earlier_title_kept', 'earlier_abstract_decision'])
    for i, c in enumerate(order, 1):
        r = by[c]; w.writerow([f"T{i:04d}", c, c in sample, r['in_qgs'], r['corpus_key'], r['earlier_title_kept'], r['earlier_abstract_decision']])
with open(f'{OUT}/phase2c.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['cand_id', 'venue', 'type', 'venue_class', 'kept'])
    for r in S: w.writerow([r['cand_id'], r['venue'], r['type'], r['k'], r['k'] in KEEP])

print("records after the two term filters:", len(S))
for k, v in cnt.most_common(): print(f"  {v:5d}  {k}{'' if k in KEEP else '  (removed)'}")
print("kept for title screening:", len(keep), "| removed:", len(S) - len(keep), "| both authors:", n)
q = [r for r in S if r['in_qgs'] == 'True']; print("QGS records:", len(q), "| kept:", sum(r['k'] in KEEP for r in q), "| in the both-author rows:", sum(r['cand_id'] in sample for r in q))
found = [r for r in S if r['corpus_key']]; print("corpus under the venue rule:", len(corpus), "works,", sum(r['citation_key'] in corpus for r in rows), "contributions | matched to a record:", len(found), "| kept:", sum(r['k'] in KEEP for r in found), "| in the both-author rows:", sum(r['cand_id'] in sample for r in found))
print("  corpus roles:", dict(collections.Counter(r['role'] for r in rows if r['citation_key'] in corpus)), "| snowballed works:", sum(1 for k in corpus if work[k]['qid'].startswith('S')))
print("earlier run, among kept records: title kept", collections.Counter(r['earlier_title_kept'] for r in keep).most_common(4), "| abstract", collections.Counter(r['earlier_abstract_decision'] for r in keep).most_common(6))
json.dump({'after_term_filters': len(S), 'classes': cnt, 'kept': len(keep), 'both_authors': n, 'seed': SEED}, open(f'{OUT}/phase2c_log.json', 'w'), indent=1)
