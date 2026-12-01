"""Counts behind Sections 6 and 7 of the manuscript (macros nEffect, nEffectExec, nDefOnExec, nPresDep, nPresDepT).
Run from anywhere: python3 code/final/scripts/insight_counts.py"""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
rows = list(csv.DictReader(open(DATA / "contributions_all.csv", encoding="utf-8")))
sf = list(csv.DictReader(open(DATA / "system_form.tsv", encoding="utf-8"), delimiter="\t"))
fcol = [c for c in sf[0] if c != "rid"][0]
form = {r["rid"]: r[fcol] for r in sf}

has = lambda v, c: c in (v or "").split("+")
executing = lambda r: form.get(r["rid"], "") in ("exec_agent", "exec_app")
applies = lambda r: r["preservation_support"] not in ("", "--")

E = [r for r in rows if has(r["outcome_evidence"], "E")]
defenses = [r for r in rows if r["role"] == "defense"]
pres = [r for r in rows if applies(r)]
tested = [r for r in pres if has(r["preservation_support"], "T")]
triggers = [r for r in pres if r["role"] == "attack" and r["lifecycle_surface"] == "training"]

print("contributions:", len(rows), "| works:", len({r["citation_key"] for r in rows}))
print("nEffect", len(E), "| nEffectExec", sum(executing(r) for r in E))
print("nDefOnExec", sum(executing(r) for r in defenses), "of", len(defenses))
print("nPresDep", len(pres), dict(Counter(r["role"] for r in pres)))
print("nPresDepT", len(tested), dict(Counter(r["role"] for r in tested)), "| works:", len({r["citation_key"] for r in tested}))
print("training attacks relying on preservation:", len(triggers), "| with paired tests:", sum(has(r["preservation_support"], "T") for r in triggers))
