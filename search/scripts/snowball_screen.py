"""Screen snowballing results with the automated rules of the database search.

Usage: python -I scripts/snowball_screen.py
Reads snowball/refe.jsonl and snowball/cita.jsonl, removes records already among the search candidates,
applies the date window and the title/abstract term rules of screen_auto.py plus the code-term group of the
search string, and drops records with no peer-reviewed venue (E6). Writes snowball/screen_auto.csv and
snowball/to_screen.csv (records left for title and abstract screening).
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from screen_auto import ABSTRACT_RE, TITLE_RE  # noqa: E402
from search_terms import CODE_TERMS, DATE_FROM, DATE_TO  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SB = ROOT / "snowball"
CODE_RE = re.compile("|".join(re.escape(t) for t in CODE_TERMS) + r"|\bcode\b|program|software|\bSQL\b|binar|copilot|"
                     r"smart contract|verilog|\bRTL\b", re.I)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def main():
    cands = list(csv.DictReader(open(ROOT / "candidates.csv", encoding="utf-8")))
    seen_doi = {c["doi"].lower() for c in cands if c["doi"]}
    seen_arx = {c["arxiv"] for c in cands if c["arxiv"]}
    seen_title = {norm(c["title"]) for c in cands}
    recs, links = {}, 0
    for name in ("refe.jsonl", "cita.jsonl"):
        for line in open(SB / name, encoding="utf-8"):
            r = json.loads(line)
            if not r.get("paperId"):
                continue
            links += 1
            rec = recs.setdefault(r["paperId"], {**r, "via": set(), "seeds": set()})
            rec["via"].add(r["rel"][:4])
            rec["seeds"].add(r["seed"])
    rows, n = [], {"links": links, "unique": len(recs)}
    for pid, r in recs.items():
        ext = r.get("externalIds") or {}
        doi, arx = (ext.get("DOI") or "").lower(), ext.get("ArXiv") or ""
        date = r.get("publicationDate") or (f'{r["year"]}-01-01' if r.get("year") else "")
        venue = r.get("venue") or ""
        text = f'{r.get("title") or ""} {r.get("abstract") or ""}'
        if (doi and doi in seen_doi) or (arx and arx in seen_arx) or norm(r.get("title")) in seen_title:
            reason = "already a search candidate"
        elif not date or date < DATE_FROM or date > DATE_TO:
            reason = "outside date window"
        elif not (TITLE_RE.search(r.get("title") or "") or ABSTRACT_RE.search(r.get("abstract") or "")):
            reason = "no security term in title and no attack term in abstract"
        elif not CODE_RE.search(text):
            reason = "no code term"
        elif not venue or venue.lower() in {"arxiv.org", "arxiv"}:
            reason = "E6 no peer-reviewed venue"
        else:
            reason = ""
        rows.append({"s2id": pid, "title": r.get("title") or "", "date": date, "venue": venue, "doi": doi,
                     "arxiv": arx, "via": "+".join(sorted(r["via"])), "n_seeds": len(r["seeds"]),
                     "seeds": ";".join(sorted(r["seeds"])[:5]), "reason": reason,
                     "abstract": (r.get("abstract") or "").replace("\n", " ")})
    rows.sort(key=lambda x: (x["reason"], -x["n_seeds"]))
    for path, keep in ((SB / "screen_auto.csv", rows), (SB / "to_screen.csv", [x for x in rows if not x["reason"]])):
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(keep)
    from collections import Counter
    n.update(Counter(x["reason"] or "to screen" for x in rows))
    print(json.dumps(n, indent=1))


if __name__ == "__main__":
    main()
