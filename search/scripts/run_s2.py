"""Export Semantic Scholar bulk-search results (title/abstract text match).

Usage: python -I scripts/run_s2.py <out_dir>
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from search_terms import (ATTACK_CODE_TERMS, ATTACK_TERMS, CODE_TERMS, GEN_CODE_TERMS,  # noqa: E402
                          GEN_SECURITY_TERMS, LEARNING_TERMS, SECURITY_TERMS)

GROUPS = {"q1": (CODE_TERMS, SECURITY_TERMS), "q2": (GEN_CODE_TERMS, GEN_SECURITY_TERMS),
          "q3": (ATTACK_CODE_TERMS, ATTACK_TERMS)}
NAME = "q1"

API = "https://api.semanticscholar.org/graph/v1/paper/search/bulk?"
FIELDS = "title,abstract,year,venue,publicationDate,externalIds,publicationTypes"


def group(terms: list[str]) -> str:
    return "(" + " | ".join(f'"{t}"' if " " in t else t for t in terms) + ")"


def query(with_learning: bool) -> str:
    code, sec = GROUPS[NAME]
    q = f"{group(code)} + {group(sec)}"
    return f"{q} + {group(LEARNING_TERMS)}" if with_learning and NAME == "q1" else q


def fetch(params: dict) -> dict:
    url = API + urllib.parse.urlencode(params)
    for attempt in range(12):
        try:
            with urllib.request.urlopen(url, timeout=120) as resp:
                return json.load(resp)
        except Exception as exc:
            wait = min(60, 5 * (attempt + 1))
            print(f"retry {attempt + 1}: {exc!r}; sleeping {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Semantic Scholar request failed")


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    dates = "2017-01-01:2026-06-30"
    base = fetch({"query": query(False), "publicationDateOrYear": dates, "fields": "title"})
    records, token, total = [], None, None
    while True:
        params = {"query": query(True), "publicationDateOrYear": dates, "fields": FIELDS}
        if token:
            params["token"] = token
        time.sleep(2)
        data = fetch(params)
        total = data.get("total", total)
        records.extend(data.get("data", []))
        token = data.get("token")
        print(len(records), total, file=sys.stderr)
        if not token:
            break
    (out_dir / f"s2_records_{NAME}.json").write_text(json.dumps(records))
    meta = {"service": "Semantic Scholar bulk search", "run_date": time.strftime("%Y-%m-%d"),
            "base_query": query(False), "base_hits": base.get("total"),
            "filtered_query": query(True), "filtered_hits": total, "exported": len(records)}
    (out_dir / f"s2_meta_{NAME}.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({k: meta[k] for k in ("base_hits", "filtered_hits", "exported")}))


if __name__ == "__main__":
    if len(sys.argv) > 2:
        NAME = sys.argv[2]
    main(Path(sys.argv[1]))
