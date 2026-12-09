"""Export the filtered OpenAlex result set page by page (cursor paging).

Writes raw/openalex_page_NNN.json and raw/openalex_meta.json.
Usage: python -I scripts/run_openalex.py <out_dir>
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from search_terms import DATE_FROM, DATE_TO, boolean_query, filtered_query, q2, q3  # noqa: E402

QUERIES = {"q1": filtered_query, "q2": q2, "q3": q3}

API = "https://api.openalex.org/works?"
FIELDS = "id,doi,title,publication_date,type,language,primary_location,ids,abstract_inverted_index"


def fetch(params: dict) -> tuple[dict, dict]:
    url = API + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as resp:
                return json.load(resp), dict(resp.headers)
        except Exception as exc:  # retry transient network errors
            wait = 5 * (attempt + 1)
            print(f"retry {attempt + 1} after {exc!r}; sleeping {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"failed: {url[:200]}")


def main(out_dir: Path, name: str = "q1") -> None:
    query = QUERIES[name]()
    out_dir.mkdir(parents=True, exist_ok=True)
    date_filter = f"from_publication_date:{DATE_FROM},to_publication_date:{DATE_TO}"
    base, _ = fetch({"filter": f"title_and_abstract.search:{boolean_query() if name == 'q1' else query},{date_filter}",
                     "per-page": 1, "select": "id"})
    # Unauthenticated cursor paging is refused beyond page 1, so basic page
    # paging is used (valid up to 10,000 records).
    page, total = 0, None
    while True:
        data, headers = fetch({"filter": f"title_and_abstract.search:{query},{date_filter}",
                               "per-page": 200, "page": page + 1, "select": FIELDS,
                               "sort": "publication_date:asc"})
        total = data["meta"]["count"]
        if not data["results"]:
            break
        page += 1
        (out_dir / f"openalex_{name}_page_{page:03d}.json").write_text(json.dumps(data["results"]))
        print(page, len(data["results"]), headers.get("x-ratelimit-remaining"), file=sys.stderr)
        time.sleep(0.2)
    meta = {
        "service": "OpenAlex API (title_and_abstract.search)",
        "run_date": time.strftime("%Y-%m-%d"),
        "date_window": [DATE_FROM, DATE_TO],
        "query_name": name,
        "base_query": boolean_query() if name == "q1" else query,
        "base_hits": base["meta"]["count"],
        "filtered_query": query,
        "filtered_hits": total,
        "pages": page,
    }
    (out_dir / f"openalex_meta_{name}.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({k: meta[k] for k in ("base_hits", "filtered_hits", "pages")}))


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "q1")
