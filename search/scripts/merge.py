"""Merge and deduplicate the three exports into candidates.csv.

Usage: python -I scripts/merge.py <raw_dir> <out_csv>
Keys: DOI, arXiv id, then normalized title. Abstracts are kept for screening.
"""
import csv
import glob
import json
import re
import sys
from pathlib import Path


def norm_title(t: str) -> str:
    t = (t or "").lower()
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"[^a-z0-9]+", "", t)


def norm_doi(d: str) -> str:
    d = (d or "").lower().strip()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d)


def arxiv_id(s: str) -> str:
    m = re.search(r"(\d{4}\.\d{4,5})", s or "")
    return m.group(1) if m else ""


def inverted_to_text(inv: dict | None) -> str:
    if not inv:
        return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)


def load(raw: Path) -> list[dict]:
    recs = []
    for f in sorted(glob.glob(str(raw / "openalex" / "openalex_q*_page_*.json"))):
        qn = re.search(r"_(q\d)_", f).group(1)
        for r in json.load(open(f)):
            loc = (r.get("primary_location") or {}).get("source") or {}
            ids = r.get("ids") or {}
            recs.append({"source": "openalex", "query": qn, "title": r.get("title") or "",
                         "abstract": inverted_to_text(r.get("abstract_inverted_index")),
                         "date": r.get("publication_date") or "", "venue": loc.get("display_name") or "",
                         "type": r.get("type") or "", "language": r.get("language") or "",
                         "doi": norm_doi(r.get("doi")),
                         "arxiv": arxiv_id(json.dumps(ids)) if "arxiv" in json.dumps(ids).lower() else "",
                         "url": r.get("id")})
    for f in sorted(glob.glob(str(raw / "arxiv" / "arxiv_records_q*.json"))):
      qn = re.search(r"_(q\d)\.json", f).group(1)
      for r in json.load(open(f)):
        recs.append({"source": "arxiv", "query": qn, "title": r["title"], "abstract": r["abstract"],
                     "date": r["published"][:10], "venue": r.get("journal_ref") or "arXiv",
                     "type": "preprint", "language": "en", "doi": norm_doi(r.get("doi")),
                     "arxiv": arxiv_id(r["id"]), "url": r["id"]})
    for f in sorted(glob.glob(str(raw / "s2" / "s2_records_q*.json"))):
      qn = re.search(r"_(q\d)\.json", f).group(1)
      for r in json.load(open(f)):
        ext = r.get("externalIds") or {}
        recs.append({"source": "s2", "query": qn, "title": r.get("title") or "", "abstract": r.get("abstract") or "",
                     "date": r.get("publicationDate") or str(r.get("year") or ""),
                     "venue": r.get("venue") or "", "type": ";".join(r.get("publicationTypes") or []),
                     "language": "", "doi": norm_doi(ext.get("DOI")), "arxiv": ext.get("ArXiv") or "",
                     "url": f"https://www.semanticscholar.org/paper/{r.get('paperId', '')}"})
    return recs


def merge(recs: list[dict]) -> list[dict]:
    groups: list[dict] = []
    index: dict[str, int] = {}
    for r in recs:
        keys = [k for k in (f"doi:{r['doi']}" if r["doi"] else "", f"arxiv:{r['arxiv']}" if r["arxiv"] else "",
                            f"title:{norm_title(r['title'])}" if len(norm_title(r["title"])) > 15 else "") if k]
        hit = next((index[k] for k in keys if k in index), None)
        if hit is None:
            hit = len(groups)
            groups.append({**r, "sources": {r["source"]}, "queries": {r["query"]}})
        else:
            g = groups[hit]
            g["sources"] = g["sources"] | {r["source"]}
            g["queries"] = g["queries"] | {r["query"]}
            for f in ("abstract", "doi", "arxiv", "venue", "language"):
                if not g[f] and r[f]:
                    g[f] = r[f]
            if r["source"] != "arxiv" and g["venue"] in ("", "arXiv") and r["venue"]:
                g["venue"] = r["venue"]
        for k in keys:
            index.setdefault(k, hit)
    return groups


def main(raw: Path, out_csv: Path) -> None:
    recs = load(raw)
    groups = merge(recs)
    fields = ["cand_id", "title", "date", "venue", "type", "language", "doi", "arxiv", "sources", "queries", "url", "abstract"]
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for i, g in enumerate(groups, 1):
            w.writerow({**{f: g.get(f, "") for f in fields}, "cand_id": f"N{i:05d}",
                        "sources": ";".join(sorted(g["sources"])),
                        "queries": ";".join(sorted(g["queries"]))})
    print(json.dumps({"exported_records": len(recs), "after_dedup": len(groups)}))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
