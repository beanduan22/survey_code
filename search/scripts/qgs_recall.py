"""Match the existing corpus (quasi-gold standard) against candidates.csv.

Usage: python -I scripts/qgs_recall.py <corpus.csv> <bib> <candidates.csv> <out_csv>
Writes one row per corpus work with the matched candidate id (or blank).
"""
import csv
import difflib
import json
import re
import sys


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", re.sub(r"[{}\\]", "", (t or "").lower()))


def bib_fields(bib_text: str) -> dict[str, dict]:
    out = {}
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", bib_text, re.S):
        key, body = m.group(1).strip(), m.group(2)
        f = {}
        for fm in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", body):
            f[fm.group(1).lower()] = fm.group(2)
        out[key] = f
    return out


def main(corpus_csv, bib, cand_csv, out_csv):
    corpus = list(csv.DictReader(open(corpus_csv, encoding="utf-8")))
    works = {}
    for r in corpus:
        works.setdefault(r["work_id"], r["citation_key"])
    bibs = bib_fields(open(bib, encoding="utf-8").read())
    cands = list(csv.DictReader(open(cand_csv, encoding="utf-8")))
    by_title = {norm(c["title"]): c for c in cands}
    by_doi = {c["doi"]: c for c in cands if c["doi"]}
    titles = list(by_title)
    rows, found = [], 0
    for work, key in sorted(works.items()):
        f = bibs.get(key, {})
        t, doi = norm(f.get("title", "")), (f.get("doi") or "").lower()
        hit = by_doi.get(doi) if doi else None
        how = "doi" if hit else ""
        if not hit and t in by_title:
            hit, how = by_title[t], "title"
        if not hit and t:
            close = difflib.get_close_matches(t, titles, n=1, cutoff=0.9)
            if close:
                hit, how = by_title[close[0]], "fuzzy"
        found += bool(hit)
        rows.append({"work_id": work, "citation_key": key, "bib_title": f.get("title", ""),
                     "matched": hit["cand_id"] if hit else "", "how": how,
                     "cand_title": hit["title"] if hit else ""})
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({"works": len(works), "found": found, "recall": round(found / len(works), 3)}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
