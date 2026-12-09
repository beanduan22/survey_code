"""Search-string definition shared by all database runners.

The string pairs a code-system term group with a security/robustness term group
and is applied to titles and abstracts. Date window: 2017-01-01 to 2026-06-30.
"""

DATE_FROM = "2017-01-01"
DATE_TO = "2026-06-30"

CODE_TERMS = [
    "code model", "code models", "models of code", "source code",
    "code generation", "code completion", "code LLM", "code LLMs",
    "code language model", "code language models", "language models for code",
    "LLMs for code", "neural code", "pre-trained code", "pretrained code",
    "code intelligence", "coding assistant", "coding assistants",
    "coding agent", "coding agents", "Copilot", "code summarization",
    "code search", "clone detection", "binary code", "program repair",
    "text-to-SQL", "vulnerability detection", "authorship attribution",
    "code comment generation", "method name prediction",
]

SECURITY_TERMS = [
    "adversarial", "backdoor", "trojan", "poisoning", "prompt injection",
    "jailbreak", "membership inference", "memorization", "data extraction",
    "privacy", "leakage", "watermark", "insecure code", "secure code generation",
    "malicious code", "robustness", "unlearning", "package hallucination",
]


def quoted(term):
    return f'"{term}"' if " " in term or "-" in term else term


def boolean_query(code_terms=CODE_TERMS, security_terms=SECURITY_TERMS):
    code = " OR ".join(quoted(t) for t in code_terms)
    sec = " OR ".join(quoted(t) for t in security_terms)
    return f"({code}) AND ({sec})"

LEARNING_TERMS = [
    "neural", "deep learning", "machine learning", "language model",
    "language models", "LLM", "LLMs", "transformer", "pre-trained",
    "pretrained", "BERT", "CodeBERT", "GPT", "Codex", "ChatGPT",
    "Copilot", "coding agent", "coding agents", "code model", "code models",
]


def filtered_query():
    learn = " OR ".join(quoted(t) for t in LEARNING_TERMS)
    return f"{boolean_query()} AND ({learn})"


# Refinement after the quasi-gold-standard check (see qgs_match.csv):
# Q2 targets generated-code security, which uses generic security vocabulary;
# Q3 targets attack papers on code models phrased with "attack(s)".
GEN_CODE_TERMS = [
    "code generation", "code completion", "code LLM", "code LLMs", "coding assistant",
    "coding assistants", "code assistant", "code assistants", "coding agent", "coding agents",
    "Copilot", "AI-generated code", "LLM-generated code", "generated code", "AI coding",
    "vibe coding", "code generated", "programming assistant", "code agents",
]
GEN_SECURITY_TERMS = [
    "security", "secure", "vulnerable", "vulnerabilities", "CWE", "hallucination",
    "hallucinations", "malicious", "misuse", "license", "risky", "unsafe", "attack",
]
ATTACK_CODE_TERMS = [
    "code model", "code models", "models of code", "binary code", "code similarity",
    "pre-trained code", "pretrained code", "code language model", "code language models",
    "neural code", "code representation", "code intelligence", "code embeddings",
]
ATTACK_TERMS = ["attack", "attacks", "attacker", "evasion", "perturbation", "fragility", "misleading"]


def q2():
    return boolean_query(GEN_CODE_TERMS, GEN_SECURITY_TERMS)


def q3():
    return boolean_query(ATTACK_CODE_TERMS, ATTACK_TERMS)
