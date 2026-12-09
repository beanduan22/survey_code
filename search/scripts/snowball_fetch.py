"""Forward and backward snowballing over the included set (Semantic Scholar graph API).

Usage: python -I scripts/snowball_fetch.py <seed_keys.txt> <out_dir>
Seeds are citation keys; identifiers come from the bib (doi, eprint/arXiv url) or a title search.
Writes seeds.tsv (key -> S2 id) and refs.jsonl / cites.jsonl (one record per linked paper).
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIBS = [ROOT.parents[1] / "latex" / "Neural_Code_Security_Survey_FINAL.bib", ROOT / "bib" / "new_works.bib"]
API = "https://api.semanticscholar.org/graph/v1/paper/"
FIELDS = "paperId,title,year,venue,publicationDate,externalIds,publicationTypes,abstract"


def get(url, data=None):
    for attempt in range(10):
        try:
            req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.load(resp)
        except Exception as exc:  # rate limit or transient error
            print("retry", attempt, exc, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(url)


def ident(key, bib):
    m = re.search(r"@\w+\{" + re.escape(key) + r",(.*?)\n\}", bib, re.S)
    body = m.group(1) if m else ""
    doi = re.search(r"doi\s*=\s*\{([^}]+)\}", body, re.I)
    if doi and "arxiv" not in doi.group(1).lower():
        return "DOI:" + doi.group(1).strip()
    arx = re.search(r"(?:eprint\s*=\s*\{|arxiv\.org/(?:abs|pdf|html)/|arXiv:)(\d{4}\.\d{4,5})", body, re.I)
    if arx:
        return "ARXIV:" + arx.group(1)
    t = re.search(r"title\s*=\s*\{+(.+?)\}+,?\s*\n", body)
    return "TITLE:" + re.sub(r"[{}\\]", "", t.group(1)) if t else None


def main():
    keys = [k.strip() for k in open(sys.argv[1]) if k.strip()]
    out = Path(sys.argv[2])
    bib = "".join(p.read_text(encoding="utf-8") for p in BIBS)
    ids = {k: ident(k, bib) for k in keys}
    seeds = {}
    seed_file = out / "seeds.tsv"
    if seed_file.exists():
        for line in list(open(seed_file, encoding="utf-8"))[1:]:
            k, _, sid = line.rstrip("\n").split("\t")
            if sid:
                seeds[k] = sid
    batch = [(k, i) for k, i in ids.items() if i and not i.startswith("TITLE:") and k not in seeds]
    for s in range(0, len(batch), 400) if batch else []:
        part = batch[s:s + 400]
        res = get(API + "batch?fields=paperId,title", {"ids": [i for _, i in part]})
        for (k, _), p in zip(part, res):
            if p:
                seeds[k] = p["paperId"]
    for k, i in ids.items():
        if k in seeds or not i:
            continue
        title = i[6:] if i.startswith("TITLE:") else None
        if title is None:
            m = re.search(r"title\s*=\s*\{+(.+?)\}+,?\s*\n", re.search(r"@\w+\{" + re.escape(k) + r",(.*?)\n\}", bib, re.S).group(1))
            title = re.sub(r"[{}\\]", "", m.group(1))
        r = get(API + "search/match?" + urllib.parse.urlencode({"query": title, "fields": "paperId,title"}))
        if r.get("data"):
            seeds[k] = r["data"][0]["paperId"]
        time.sleep(1)
    with open(out / "seeds.tsv", "w", encoding="utf-8") as fh:
        fh.write("key\tidentifier\ts2id\n")
        for k in keys:
            fh.write(f"{k}\t{ids[k]}\t{seeds.get(k, '')}\n")
    for rel in ("references", "citations"):
        path = out / f"{rel[:4]}.jsonl"
        done = {json.loads(line)["seed"] for line in open(path, encoding="utf-8")} if path.exists() else set()
        with open(path, "a", encoding="utf-8") as fh:
            for k, pid in seeds.items():
                if k in done:
                    continue
                off = 0
                while True:
                    r = get(API + f"{pid}/{rel}?" + urllib.parse.urlencode({"fields": FIELDS, "limit": 1000, "offset": off}))
                    # publishers can withhold reference lists; S2 then returns data = null
                    for d in r.get("data") or []:
                        p = d.get("citedPaper" if rel == "references" else "citingPaper") or {}
                        if p.get("paperId"):
                            fh.write(json.dumps({"seed": k, "rel": rel, **p}) + "\n")
                    if "next" not in r:
                        break
                    off = r["next"]
                fh.write(json.dumps({"seed": k, "rel": rel, "paperId": None}) + "\n")  # completion marker
                fh.flush()
                time.sleep(1.1)
    print(len(keys), "seeds;", len(seeds), "resolved")


if __name__ == "__main__":
    main()
