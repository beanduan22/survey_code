"""Automated screening phases (documented rules, no judgment calls).

Usage: python -I scripts/screen_auto.py <candidates.csv> <qgs_match.csv> <out.csv>

Phase 1 (format): drop non-English records, non-research document types,
and records dated after the 30 June 2026 cutoff.
Phase 2 (relevance): keep records whose title contains a security or
robustness term from TITLE_TERMS, or whose abstract names an attack (ABSTRACT_RE). Each phase reports quasi-gold-standard loss.
"""
import csv
import json
import re
import sys

EXCLUDED_TYPES = {"dissertation", "dataset", "software", "editorial", "paratext", "peer-review",
                  "erratum", "retraction", "letter", "conference-abstract", "book", "supplementary-materials",
                  "standard", "grant"}
CUTOFF = "2026-06-30"

TITLE_TERMS = [
    r"adversar", r"attack", r"robust", r"backdoor", r"trojan", r"poison", r"inject", r"jailbreak",
    r"secur", r"vulnerab", r"insecure", r"malicious", r"malware", r"privacy", r"private", r"leak",
    r"memoriz", r"memoris", r"membership", r"extract", r"watermark", r"provenance", r"unlearn",
    r"hallucinat", r"license", r"licens", r"steal", r"threat", r"safety", r"unsafe", r"risk",
    r"trust", r"evasion", r"evade", r"stealth", r"imperceptib", r"perturb", r"fragil", r"mislead",
    r"deceiv", r"decept", r"cwe", r"exploit", r"defen", r"protect", r"detect(ing|ion|or)? (ai|machine|llm|chatgpt)",
    r"(ai|llm|machine|chatgpt)[- ]generated", r"written by", r"authorship", r"red[- ]team", r"harm",
    r"recitation", r"copyright", r"misuse", r"hijack", r"sabotag", r"guard", r"shield",
]
TITLE_RE = re.compile("|".join(TITLE_TERMS), re.I)
# Defenses and robustness tests often name only the method in the title and
# state the threat in the abstract; a short list of attack terms covers them.
ABSTRACT_RE = re.compile(r"adversarial|backdoor|poison|trojan|jailbreak|prompt injection|\battacks?\b", re.I)


def phase1_reason(r: dict) -> str:
    types = {t.strip().lower() for t in re.split(r"[;,]", r["type"]) if t.strip()}
    if r["language"] and r["language"] != "en":
        return "non-English"
    if types and types <= EXCLUDED_TYPES:
        return f"document type: {r['type']}"
    d = r["date"] or ""
    if len(d) >= 10 and d > CUTOFF:
        return "after cutoff"
    return ""


def main(cand_csv, qgs_csv, out_csv):
    cands = list(csv.DictReader(open(cand_csv, encoding="utf-8")))
    qgs = {r["matched"] for r in csv.DictReader(open(qgs_csv, encoding="utf-8")) if r["matched"]}
    rows, stats = [], {"identified": len(cands)}
    p1 = p2 = 0
    for r in cands:
        reason = phase1_reason(r)
        phase = "phase1" if reason else ""
        if not reason:
            p1 += 1
            if not (TITLE_RE.search(r["title"]) or ABSTRACT_RE.search(r["abstract"])):
                reason, phase = "no security term in title and no attack term in abstract", "phase2"
            else:
                p2 += 1
        rows.append({**r, "auto_phase": phase or "passed", "auto_reason": reason, "in_qgs": r["cand_id"] in qgs})
    stats.update({
        "after_phase1": p1, "after_phase2": p2,
        "qgs_found": len(qgs),
        "qgs_after_phase1": sum(1 for r in rows if r["in_qgs"] and r["auto_phase"] != "phase1"),
        "qgs_after_phase2": sum(1 for r in rows if r["in_qgs"] and r["auto_phase"] == "passed"),
    })
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(stats))
    for r in rows:
        if r["in_qgs"] and r["auto_phase"] != "passed":
            print("QGS dropped:", r["auto_phase"], "|", r["title"][:100], "|", r["auto_reason"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
