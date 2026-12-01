"""Phase 2 term filters with the extended title terms, and their effect on Phase 3.

Usage: python3 -I code/final/scripts/term_filters.py REPO OUT_DIR

Phase 2 keeps a record whose title contains a security or attack term (TITLE_TERMS of
code/search/scripts/screen_auto.py plus EXTRA_TERMS) or whose abstract names an attack, and whose
title names a code system or whose abstract contains at least three code-system terms (CODE_TERMS).
Phase 3 applies the venue classes of scripts/venue_filter.py. The script checks that the original
term list reproduces screening/term_filter_key.csv, then writes the records that pass with the
extended list (term_filter_key_extended.csv) and those whose outcome changes (phase2_extension_log.csv).
"""
import csv, gzip, re, sys, json, collections
csv.field_size_limit(10**9)
REPO, OUT = sys.argv[1:3]
S = f"{REPO}/code/search"; FIN = f"{REPO}/code/final"
sys.path.insert(0, f"{S}/scripts")
from screen_auto import TITLE_TERMS, ABSTRACT_RE
EXTRA_TERMS = [r"intellectual property", r"infring", r"consent", r"inclusion", r"\bsafe\b"]
CODE_TERMS = [
    r"(?<!de)(?<!en)(?<!uni)(?<!bar)cod(e|es|ing|ex|er|ers)(?![a-z]*c\b)",
    r"program", r"software", r"binar(y|ies)", r"sql", r"copilot", r"smart contract", r"solidity",
    r"verilog", r"\brtl", r"hardware description", r"compil", r"decompil", r"obfuscat", r"identifier",
    r"vulnerabilit(y|ies) (detect|repair|predict|generat)", r"vulnerability detector", r"clone", r"authorship",
    r"commit", r"pull request", r"\bbugs?\b", r"patch", r"repositor", r"\bapis?\b", r"package", r"dependenc",
    r"\bcrates?\b", r"librar(y|ies)", r"\bides?\b", r"developer", r"script", r"malware", r"webshell",
    r"function", r"static analy", r"backend", r"reverse engineering", r"\bllvm\b", r"regular expression", r"\bregex",
    r"javascript", r"python", r"\bjava\b", r"c\+\+", r"\brust\b", r"agent", r"edit suggestion", r"autocomplet",
]
CODE_RE = re.compile("|".join(CODE_TERMS), re.I)
code_rule = lambda t, a: bool(CODE_RE.search(t)) or len(CODE_RE.findall(a)) >= 3
vf = open(f"{FIN}/scripts/venue_filter.py", encoding="utf-8").read()
ns = {"re": re}; exec(vf[vf.index("GRAY = re.compile"):vf.index("KEEP = (")], ns); klass = ns["klass"]
KEEP = ("listed conference", "listed journal", "preprint", "venue unknown")
rows = list(csv.DictReader(gzip.open(f"{S}/screen_auto.csv.gz", "rt", encoding="utf-8", newline="")))
p1 = [r for r in rows if r["auto_phase"] != "phase1"]
def flow(terms):
    rx = re.compile("|".join(terms), re.I)
    sec = [r for r in p1 if rx.search(r["title"]) or ABSTRACT_RE.search(r["abstract"])]
    code = [r for r in sec if code_rule(r["title"], r["abstract"])]
    cls = collections.Counter(klass(r) for r in code)
    return sec, code, cls, [r for r in code if klass(r) in KEEP]
o, e = flow(TITLE_TERMS), flow(TITLE_TERMS + EXTRA_TERMS)
key = {r["cand_id"] for r in csv.DictReader(open(f"{FIN}/screening/term_filter_key.csv", encoding="utf-8-sig"))}
assert {r["cand_id"] for r in o[1]} == key, "original terms do not reproduce term_filter_key.csv"
rep = {"after_phase1": len(p1)}
for name, (s, c, cl, k) in (("original", o), ("extended", e)):
    rep[name] = {"no_security_or_attack_term": len(p1) - len(s), "no_code_system_term": len(s) - len(c), "after_term_filters": len(c),
                 "venue_classes": dict(cl), "removed_by_venue": len(c) - len(k), "kept_for_title_screening": len(k)}
print(json.dumps(rep, indent=1))
with open(f"{OUT}/term_filter_key_extended.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["cand_id", "added_by_extra_terms"])
    for r in e[1]: w.writerow([r["cand_id"], r["cand_id"] not in key])
old_sec = {r["cand_id"] for r in o[0]}; ORX = re.compile("|".join(TITLE_TERMS), re.I); NRX = re.compile("|".join(EXTRA_TERMS), re.I)
with open(f"{OUT}/phase2_extension_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["cand_id", "title", "venue in the search record", "year", "added term matched", "code-system term (yes / no)", "venue class", "outcome"])
    for r in sorted((r for r in e[0] if r["cand_id"] not in old_sec), key=lambda r: r["cand_id"]):
        c = code_rule(r["title"], r["abstract"]); k = klass(r)
        out = "removed, Phase 2 (no code-system term)" if not c else ("to title screening" if k in KEEP else f"removed, Phase 3 ({k})")
        w.writerow([r["cand_id"], r["title"], r["venue"], r["date"][:4], NRX.search(r["title"]).group(0).lower(), "yes" if c else "no", k, out])
