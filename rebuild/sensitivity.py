"""Sensitivity of the headline findings to the publication-type criteria (E1, E4-E6) and the final quality cut.

Compares the included corpus (contributions_all.csv) with every coded contribution that passed the
Phase 5 quality assessment and the full-text check, preprints and workshop papers included
(contributions_qac.csv). Outputs manuscript/tables/sensitivity.tex (table) and stats_sens.tex (macros).
"""
import csv
import re
import sys
from pathlib import Path

from forms import detail, form

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "latex" / "tables"
AGAINST = {"robustness defense", "input-robustness defense", "poison/backdoor defense", "runtime-context defense"}
SKILL = re.compile(r"\bskills?\b", re.I)


def oc(r: dict) -> set:
    return set(re.sub(r"[^A-Z]", "", r["outcome_evidence"]))


def measure(rows: list) -> dict:
    works = {r["citation_key"] for r in rows}
    att = [r for r in rows if r["role"] == "attack"]
    akeys = {r["citation_key"] for r in att}
    surf = lambda s: [r for r in att if r["lifecycle_surface"] == s]
    inp, trn, rt = surf("inference input"), surf("training"), surf("runtime context")
    ps = lambda r: r["preservation_support"]
    tr = [r for r in att if ps(r) not in ("--", "", "NR")]
    dfs = [r for r in rows if r["role"] == "defense"]
    ag_def = [r for r in dfs if r["defense_group"] in AGAINST]
    rtd = [r for r in dfs if r["defense_group"] == "runtime-context defense"]
    prog = [r for r in inp if r["inference_table"] == "program/binary/feature"]
    agent_works = {r["citation_key"] for r in rows if form(r) == "agent"}
    return {
        "works": len(works), "contrib": len(rows), "att": len(att),
        "agentWorks": len(agent_works),
        "inp": len(inp), "trn": len(trn), "rt": len(rt),
        "rtAgent": sum(form(r) == "agent" for r in rt),
        "rtE": sum("E" in oc(r) for r in rt),
        "inpE": sum("E" in oc(r) for r in inp), "trnE": sum("E" in oc(r) for r in trn),
        "progE": sum("E" in oc(r) for r in prog), "prog": len(prog),
        "skillAtt": sum(bool(SKILL.search(r["material"])) for r in rt),
        "tr": len(tr), "trA": sum(ps(r) == "A" for r in tr), "trT": sum("T" in ps(r) for r in tr),
        "agDef": len(ag_def), "agDefInAtt": sum(r["citation_key"] in akeys for r in ag_def),
        "agDefAdapt": sum(r["adaptive"] == "yes" for r in ag_def),
        "rtd": len(rtd), "rtdInAtt": sum(r["citation_key"] in akeys for r in rtd),
        "ptr": len([r for r in prog if ps(r) not in ("--", "", "NR")]),
        "ptrA": sum(ps(r) == "A" for r in prog), "ptrT": sum("T" in ps(r) for r in prog),
        "ptrU": sum("U" in ps(r) for r in prog),
        **form_evidence(rows),
        **era(rows),
    }


def era(rows: list) -> dict:
    """Counts before 2025 and since, for the shift statements in RQ1."""
    late = lambda r: r["year"] in ("2025", "2026")
    order = ["task", "llm", "agent"]
    wform, wyear = {}, {}
    for r in rows:
        k = r["citation_key"]
        wform[k] = max(wform.get(k, form(r)), form(r), key=order.index)
        wyear[k] = r["year"]
    att = [r for r in rows if r["role"] == "attack"]
    dfs = [r for r in rows if r["role"] == "defense"]
    out_grp = {"generation-security defense", "provenance/unlearning", "provenance"}
    rt = [r for r in att if r["lifecycle_surface"] == "runtime context"]
    return {
        "worksEarly": sum(y not in ("2025", "2026") for y in wyear.values()),
        "genWorksEarly": sum(wform[k] != "task" and wyear[k] not in ("2025", "2026") for k in wform),
        "genWorksLate": sum(wform[k] != "task" and wyear[k] in ("2025", "2026") for k in wform),
        "taskWorksEarly": sum(wform[k] == "task" and wyear[k] not in ("2025", "2026") for k in wform),
        "attEarly": sum(not late(r) for r in att), "attLate": sum(late(r) for r in att),
        "defEarly": sum(not late(r) for r in dfs), "defLate": sum(late(r) for r in dfs),
        "defOutLate": sum(late(r) and r["defense_group"] in out_grp for r in dfs),
        "rtEarly": sum(not late(r) for r in rt), "rtLate": sum(late(r) for r in rt),
        "agentWorksLate": sum(wform[k] == "agent" and wyear[k] in ("2025", "2026") for k in wform),
    }


def form_evidence(rows: list) -> dict:
    """Per system form: contributions, demonstrated effects (E), execution (X), model or judgment only (R/L)."""
    out = {}
    for f in ("task", "llm", "agent"):
        s = [r for r in rows if form(r) == f]
        cap = f.capitalize()
        out[f"form{cap}"] = len(s)
        out[f"form{cap}E"] = sum("E" in oc(r) for r in s)
        out[f"form{cap}X"] = sum("X" in oc(r) for r in s)
        out[f"form{cap}Model"] = sum(bool(oc(r)) and oc(r) <= set("RL") for r in s)
    return out


def wilson(a: int, b: int) -> tuple:
    if not b:
        return (0, 0)
    z, p = 1.96, a / b
    d = 1 + z * z / b
    c = (p + z * z / (2 * b)) / d
    h = z * ((p * (1 - p) / b + z * z / (4 * b * b)) ** 0.5) / d
    return (round(100 * max(0, c - h)), round(100 * min(1, c + h)))


def pci(a: int, b: int) -> str:
    """count/denominator with percentage and 95% Wilson interval."""
    if not b:
        return "--"
    lo, hi = wilson(a, b)
    return f"{a}/{b} ({round(100 * a / b)}; {lo}--{hi})"


def pct(a: int, b: int) -> str:
    if not b:
        return "0/0"
    v = round(100 * a / b)
    return f"{a}/{b} ({'<1' if a and not v else v}\\%)"


def form_table(inc: dict, allc: dict) -> str:
    """Outcome evidence by system form, included corpus and all coded works."""
    names = [("Task", "Task-specific code model"), ("Llm", "Code LLM"), ("Agent", "Code-executing system")]
    cell = lambda d, f, k: pct(d[f"form{f}{k}"], d[f"form{f}"])
    body = "\n".join(f"{label} & {inc['form' + f]} & {cell(inc, f, 'Model')} & {cell(inc, f, 'X')} & {cell(inc, f, 'E')} "
                     f"& {inc['works' + f]} & {inc['works' + f + 'E']} & {cell(allc, f, 'E')} \\\\" for f, label in names)
    return "\n".join([
        "% Generated by rebuild/sensitivity.py; do not edit.",
        "\\begin{table*}[t]", "\\centering", "\\small",
        "\\caption{Outcome evidence by the system form a contribution evaluates. Model only: success decided by a "
        "model metric, lexical match, or judgment (R/L) alone. X: execution. E: demonstrated security effect. "
        "Works: a work counts once per form and as E if any of its contributions is. All coded: included works and the works removed by the final criteria together (Section~\\ref{sec:limitations}). A code-executing system runs generated code, queries, or tool calls as part of its own operation (coding agents and LLM-integrated applications).}",
        "\\label{tab:form-evidence}", "\\footnotesize\\setlength{\\tabcolsep}{3.5pt}",
        "\\begin{tabular}{@{}lrrrrrrr@{}}", "\\toprule",
        " & \\multicolumn{4}{c}{\\textbf{Included, contributions}} & \\multicolumn{2}{c}{\\textbf{Included, works}} & \\textbf{All coded} \\\\",
        "\\cmidrule(lr){2-5}\\cmidrule(lr){6-7}\\cmidrule(l){8-8}",
        "\\textbf{System form} & \\textbf{N} & \\textbf{Model only} & \\textbf{X} & \\textbf{E} & \\textbf{N} & \\textbf{E} & \\textbf{E} \\\\",
        "\\midrule", body, "\\bottomrule", "\\end{tabular}", "\\end{table*}", ""])


def tsv(name: str) -> dict:
    return {r["rid"]: r for r in csv.DictReader(open(HERE / name, encoding="utf-8"), delimiter="\t")}


def stage_counts() -> dict:
    from collections import Counter
    c = Counter(r["stage"] for r in csv.DictReader(open(HERE / "exec_defense_stage.tsv", encoding="utf-8"), delimiter="\t"))
    keys = ("model_input", "action_review", "ingestion", "authorization", "predeployment", "execution")
    return {k.replace("_", ""): c.get(k, 0) for k in keys} | {"total": sum(c.values())}


def extras(rows: list) -> dict:
    """Included-corpus measures from the hand classifications (operator class, defense origin, work-level evidence)."""
    op, origin = tsv("operator_class.tsv"), tsv("defense_origin.tsv")
    att = [r for r in rows if r["role"] == "attack"]
    akeys = {r["citation_key"] for r in att}
    ag_def = [r for r in rows if r["role"] == "defense" and r["defense_group"] in AGAINST]
    in_att = [r for r in ag_def if r["citation_key"] in akeys]
    opc = lambda c: sum(1 for r in att if op.get(r["rid"], {}).get("class") == c)
    prog = [r for r in att if r["inference_table"] == "program/binary/feature"]
    popc = lambda c: sum(1 for r in prog if op.get(r["rid"], {}).get("class") == c and r["preservation_support"] == "A")
    out = {
        "opRename": opc("rename_insert"), "opCompiler": opc("compiler_pass"), "opStructural": opc("structural"),
        "opPrompt": opc("prompt_nl"), "trU": sum("U" in r["preservation_support"] for r in att),
        "ptrRename": popc("rename_insert"), "ptrCompiler": popc("compiler_pass"), "ptrStructural": popc("structural"),
        "defBaseline": sum(r["rid"] in origin for r in in_att),
        "defOwn": sum(r["rid"] not in origin for r in in_att),
        "defStandalone": len(ag_def) - len(in_att),
        **{f"stage{k.capitalize()}": v for k, v in stage_counts().items()},
        "execAgentWorks": len({r["citation_key"] for r in rows if detail(r) == "exec_agent"}),
        "execAppWorks": len({r["citation_key"] for r in rows if detail(r) == "exec_app"}),
    }
    for f in ("task", "llm", "agent"):
        ks = {r["citation_key"] for r in rows if form(r) == f}
        ke = {r["citation_key"] for r in rows if form(r) == f and "E" in oc(r)}
        out[f"works{f.capitalize()}"] = len(ks)
        out[f"works{f.capitalize()}E"] = len(ke)
    return out


def main() -> int:
    inc_rows = list(csv.DictReader(open(HERE / "contributions_all.csv", encoding="utf-8")))
    all_rows = list(csv.DictReader(open(HERE / "contributions_qac.csv", encoding="utf-8")))
    why = {r["citation_key"]: r["reason"] for r in csv.DictReader(open(HERE / "strict_excluded.tsv", encoding="utf-8"), delimiter="\t")}
    inc_keys = {r["citation_key"] for r in inc_rows}
    exc_rows = [r for r in all_rows if r["citation_key"] not in inc_keys and not why.get(r["citation_key"], "").startswith("QAC1")]
    pre_rows = [r for r in exc_rows if why.get(r["citation_key"], "").startswith("E6")]
    oth_rows = [r for r in exc_rows if not why.get(r["citation_key"], "").startswith("E6")]
    inc, exc, pre, oth = measure(inc_rows), measure(exc_rows), measure(pre_rows), measure(oth_rows)
    allc = measure(inc_rows + exc_rows)
    inc.update(extras(inc_rows))
    spec = [
        ("Works on code-executing systems", "agentWorks", "works"),
        ("Runtime-context share of attacks", "rt", "att"),
        ("Runtime attacks with a demonstrated effect (E)", "rtE", "rt"),
        ("Program-transformation attacks, construction argument only", "ptrA", "ptr"),
        ("Program-transformation attacks with paired tests (T)", "ptrT", "ptr"),
        ("Program-transformation attacks with E", "progE", "prog"),
        ("Defenses against attacks evaluated in an attack paper", "agDefInAtt", "agDef"),
        ("Defenses against attacks facing an adaptive attacker", "agDefAdapt", "agDef"),
        ("Code-executing-system contributions with E", "formAgentE", "formAgent"),
        ("Task-model contributions with E", "formTaskE", "formTask"),
    ]
    rows = [(lab, pci(inc[a], inc[b]), pci(pre[a], pre[b]), pci(oth[a], oth[b])) for lab, a, b in spec]
    rows.append(("Runtime attacks through agent skills", str(inc["skillAtt"]), str(pre["skillAtt"]), str(oth["skillAtt"])))
    body = "\n".join(f"{a} & {b} & {c} & {d} \\\\" for a, b, c, d in rows)
    table = "\n".join([
        "% Generated by rebuild/sensitivity.py; do not edit.",
        "\\begin{table*}[t]", "\\centering", "\\footnotesize",
        "\\caption{Headline measures in the included corpus and in the works removed by the final criteria, all coded on full text: "
        "preprints without a peer-reviewed version (E6) and the other removals (workshop, short, and below-threshold works). "
        "Cells give count/denominator (percentage; 95\\% Wilson interval). Works out of scope under QAC1 are left out.}",
        "\\label{tab:sensitivity}",
        "\\begin{tabularx}{\\textwidth}{@{}Y R{3.0cm} R{3.0cm} R{3.0cm}@{}}", "\\toprule",
        f"\\textbf{{Measure}} & \\textbf{{Included ({inc['works']} works)}} & \\textbf{{E6 preprints ({pre['works']})}} & \\textbf{{Other removals ({oth['works']})}} \\\\",
        "\\midrule", body, "\\bottomrule", "\\end{tabularx}", "\\end{table*}", ""])
    (OUT / "sensitivity.tex").write_text(table, encoding="utf-8")
    (OUT / "form_evidence.tex").write_text(form_table(inc, allc), encoding="utf-8")
    macros = []
    share = lambda d, a, b: round(100 * d[a] / d[b]) if d[b] else 0
    for tag, d in (("si", inc), ("se", exc), ("sp", pre), ("so", oth), ("sx", allc)):
        for name, a, b in (("PctTrA", "trA", "tr"), ("PctTrT", "trT", "tr"), ("PctDefInAtt", "agDefInAtt", "agDef"),
                           ("PctDefAdapt", "agDefAdapt", "agDef"), ("PctAgentE", "formAgentE", "formAgent"),
                           ("PctRtE", "rtE", "rt"), ("PctPtrA", "ptrA", "ptr"), ("PctPtrT", "ptrT", "ptr")):
            macros.append(f"\\newcommand{{\\{tag}{name}}}{{{share(d, a, b)}}}")
        macros += [f"\\newcommand{{\\{tag}{k[0].upper()}{k[1:]}}}{{{v}}}" for k, v in d.items()]
    vd = {l.strip() for l in open(HERE / "vuln_detection_targets.tsv", encoding="utf-8").readlines()[1:] if l.strip()}
    prog_keys = {r["citation_key"] for r in inc_rows if r["role"] == "attack" and r["inference_table"] == "program/binary/feature"}
    assert vd <= prog_keys, vd - prog_keys
    macros.append(f"\\newcommand{{\\nVulnDetAttacks}}{{{len(vd)}}}")
    (OUT / "stats_sens.tex").write_text("% Generated by rebuild/sensitivity.py; do not edit.\n" + "\n".join(macros) + "\n",
                                        encoding="utf-8")
    for r in rows:
        print(" | ".join(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
