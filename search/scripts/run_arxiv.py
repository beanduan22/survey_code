"""Export arXiv API results for the same string on titles and abstracts.

Usage: python -I scripts/run_arxiv.py <out_dir>
"""
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from search_terms import (ATTACK_CODE_TERMS, ATTACK_TERMS, CODE_TERMS, GEN_CODE_TERMS,  # noqa: E402
                          GEN_SECURITY_TERMS, LEARNING_TERMS, SECURITY_TERMS)

GROUPS = {"q1": (CODE_TERMS, SECURITY_TERMS), "q2": (GEN_CODE_TERMS, GEN_SECURITY_TERMS),
          "q3": (ATTACK_CODE_TERMS, ATTACK_TERMS)}
NAME = "q1"

API = "https://export.arxiv.org/api/query?"
NS = {"a": "http://www.w3.org/2005/Atom", "os": "http://a9.com/-/spec/opensearch/1.1/"}
DATE_RANGE = "submittedDate:[201701010000 TO 202606302359]"
PAGE = 1000


def group(terms: list[str]) -> str:
    parts = []
    for t in terms:
        q = f'"{t}"' if " " in t else t
        parts.append(f"ti:{q} OR abs:{q}")
    return "(" + " OR ".join(parts) + ")"


def query(with_learning: bool) -> str:
    code, sec = GROUPS[NAME]
    q = f"{group(code)} AND {group(sec)}"
    if with_learning and NAME == "q1":
        q += f" AND {group(LEARNING_TERMS)}"
    return f"{q} AND {DATE_RANGE}"


def fetch(q: str, start: int, n: int) -> ET.Element:
    url = API + urllib.parse.urlencode({"search_query": q, "start": start, "max_results": n,
                                        "sortBy": "submittedDate", "sortOrder": "ascending"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=180) as resp:
                return ET.fromstring(resp.read())
        except Exception as exc:
            wait = 10 * (attempt + 1)
            print(f"retry {attempt + 1}: {exc!r}; sleeping {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("arXiv request failed")


def parse(feed: ET.Element) -> list[dict]:
    out = []
    for e in feed.findall("a:entry", NS):
        out.append({
            "id": e.findtext("a:id", default="", namespaces=NS),
            "title": " ".join(e.findtext("a:title", default="", namespaces=NS).split()),
            "abstract": " ".join(e.findtext("a:summary", default="", namespaces=NS).split()),
            "published": e.findtext("a:published", default="", namespaces=NS),
            "doi": e.findtext("{http://arxiv.org/schemas/atom}doi", default="", namespaces=NS),
            "journal_ref": e.findtext("{http://arxiv.org/schemas/atom}journal_ref", default="", namespaces=NS),
        })
    return out


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    base_total = int(fetch(query(False), 0, 1).findtext("os:totalResults", namespaces=NS))
    time.sleep(3)
    q = query(True)
    total = int(fetch(q, 0, 1).findtext("os:totalResults", namespaces=NS))
    records, start = [], 0
    while start < total:
        time.sleep(3)
        batch = parse(fetch(q, start, PAGE))
        if not batch:
            print(f"empty page at {start}; retrying once", file=sys.stderr)
            time.sleep(15)
            batch = parse(fetch(q, start, PAGE))
            if not batch:
                break
        records.extend(batch)
        start += len(batch)
        print(start, total, file=sys.stderr)
    (out_dir / f"arxiv_records_{NAME}.json").write_text(json.dumps(records))
    meta = {"service": "arXiv API (ti/abs)", "run_date": time.strftime("%Y-%m-%d"),
            "base_query": query(False), "base_hits": base_total,
            "filtered_query": q, "filtered_hits": total, "exported": len(records)}
    (out_dir / f"arxiv_meta_{NAME}.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({k: meta[k] for k in ("base_hits", "filtered_hits", "exported")}))


if __name__ == "__main__":
    if len(sys.argv) > 2:
        NAME = sys.argv[2]
    main(Path(sys.argv[1]))
