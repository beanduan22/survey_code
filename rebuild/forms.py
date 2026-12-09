"""System form of a contribution: task-specific model, code LLM, or code-executing system.

A code-executing system runs generated code, queries, or tool calls as part of its own operation: coding agents
(exec_agent) and LLM-integrated applications that execute model output (exec_app). Rule-based from the coded
model_type/interface, with hand overrides in system_form.tsv.
"""
import csv
from pathlib import Path

_OV = {r["rid"]: r["form"] for r in csv.DictReader(open(Path(__file__).with_name("system_form.tsv"), encoding="utf-8"),
                                                   delimiter="\t")}


def detail(r: dict) -> str:
    """task | llm | exec_agent | exec_app"""
    if r["rid"] in _OV:
        return _OV[r["rid"]]
    mt, i = r["model_type"].lower(), r["interface"]
    if i == "AGT" or "agent" in mt:
        return "exec_agent"
    if "llm" in mt or mt.startswith("generative code") or "text-to-sql" in mt or (
            i == "GEN" and "seq2seq" not in mt and "discrimin" not in mt):
        return "llm"
    return "task"


def form(r: dict) -> str:
    """task | llm | agent (agent = any code-executing system)."""
    d = detail(r)
    return "agent" if d.startswith("exec") else d
