"""Run the demo scenarios through the real code and save transcripts to evidence/.

  rollback:  same question on v2, rollback to v1 (real `rag rollback`), same question, back to v2
  faults:    each --fault switch, plus access filtering under a fault
  router:    simple, high-risk, conflict, two-part, and the cost ceiling
Nothing here is hand-written output: every block is what the program printed.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
EV = ROOT / "evidence"
os.environ["RAG_LOG"] = str(EV / "routing_log.jsonl")
(EV / "routing_log.jsonl").unlink(missing_ok=True)

from rag.cli import render_answer  # noqa: E402
from rag.pipeline import answer, warm_up  # noqa: E402

Q_RESET = "What's the factory reset procedure for the VX-100? The customer is on 2.2."
Q_CODE = "Customer's VX-100 is showing E-4021 on the WAN page. What does it mean and what do I do?"
Q_SIMPLE = "E-4012 on a VX-100-E, what's the fix?"


def rag(*args):
    r = subprocess.run(["uv", "run", "--quiet", "rag", *args], cwd=ROOT, capture_output=True, text=True)
    return "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "VIRTUAL_ENV" not in l).strip()


def block(title, cmd, text):
    return f"### {title}\n\n```\n$ {cmd}\n{text}\n```\n"


def run(question, role="l1", faults=(), model="auto", version=None, env=None):
    old = {k: os.environ.get(k) for k in (env or {})}
    os.environ.update(env or {})
    try:
        a = answer(question, role, version=version, model_key=model, faults=faults)
    finally:
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    flags = "".join(f" --fault {f}" for f in faults)
    return a, block(f"{role} asks", f'rag ask "{question}" --role {role}{flags}', render_answer(a))


print("warm-up", warm_up("v2"), "ms"); warm_up("v1")

# ---------------------------------------------------------------- rollback
out = ["# Rollback transcript", "", f"Generated {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())} by `scripts/run_evidence.py`. "
       "The same long-running process serves every request: the version is read from `pipelines/ACTIVE` on each one, so no restart happens.", ""]
out.append(block("start state", "rag versions", rag("versions")))
rag("rollback", "--to", "v2", "--reason", "evidence run: ensure v2")
a2, t = run(Q_CODE)
out += ["## 1. On v2", "", t]
out.append(block("roll back to v1", 'rag rollback --to v1 --reason "demo: show retrieval change"', rag("rollback", "--to", "v1", "--reason", "demo: show retrieval change")))
a1, t = run(Q_CODE)
out += ["## 2. Same question on v1 (live, no restart)", "", t]
out.append(block("switch back", 'rag rollback --to v2 --reason "demo complete"', rag("rollback", "--to", "v2", "--reason", "demo complete")))
out.append(block("audit log", "tail -3 pipelines/AUDIT.log", "\n".join((ROOT / "pipelines/AUDIT.log").read_text().splitlines()[-3:])))
s2, s1 = [s["chunk_id"] for s in a2["sources"]], [s["chunk_id"] for s in a1["sources"]]
out += ["## What changed", "", f"- v2 sources: `{s2}`", f"- v1 sources: `{s1}`", f"- v1 rank of the page for the asked code (WIKI-0002): "
        f"{next((i for i, x in enumerate(s1, 1) if x.startswith('WIKI-0002')), 'not in top 5')}; v2 rank: {next((i for i, x in enumerate(s2, 1) if x.startswith('WIKI-0002')), 'not in top 5')}",
        "- The question was chosen from logged v1/v2 differences to show the change (see results/v1_v2_dev_comparison.md for the aggregate)."]
(EV / "rollback_transcript.md").write_text("\n".join(out) + "\n")

# ---------------------------------------------------------------- faults
out = ["# Fault simulation transcript", "", "Each `--fault` raises the failure at the real call site (inside the re-ranker thread, the dense search, or where the HTTPS call to the model would be), "
       "so the production fallback code is what runs. Access filters apply on every path.", ""]
for title, faults, q, role in [
    ("Normal path (baseline)", (), Q_SIMPLE, "l1"),
    ("Re-ranker fails", ("reranker",), Q_SIMPLE, "l1"),
    ("Re-ranker times out (2 s limit)", ("reranker-timeout",), Q_SIMPLE, "l1"),
    ("Dense index fails: keyword candidates, re-ranker still applies", ("dense",), Q_SIMPLE, "l1"),
    ("Selected model fails: other model answers", ("llm-primary",), Q_SIMPLE, "l1"),
    ("Both models fail: extractive passages, no generated text", ("llm-all",), Q_SIMPLE, "l1"),
    ("Everything fails at once", ("dense", "reranker", "llm-all"), Q_SIMPLE, "l1"),
    ("Access filter under fault: L1 asks for restricted content while both models are down", ("llm-all",), "How do we rotate the firmware signing key?", "l1"),
    ("Access filter under fault: keyword-only path, L1 asks for L2 content", ("dense", "reranker"), "How do I enable the debug shell on a VX-100 so I can capture WAN traffic?", "l1"),
]:
    a, t = run(q, role, faults)
    out += [f"## {title}", "", t, f"_degraded flags: {a['degraded'] or 'none'}; outcome: {a['outcome']}_", ""]
(EV / "fault_transcript.md").write_text("\n".join(out) + "\n")

# ---------------------------------------------------------------- router
out = ["# Router transcript", "", "Rules (first match wins): 1 high risk -> sonnet; 2 conflict among sources -> sonnet; 3 two or more separate sub-questions -> sonnet; 4 otherwise haiku. "
       "Cost ceiling: past the daily limit, rule 3 switches to haiku; rules 1 and 2 never downgrade.", ""]
cases = [("Simple question -> rule 4", Q_SIMPLE, {}),
         ("High risk (firmware flashing) -> rule 1", "How do I update firmware on a stack of three VX-200s, and how long will the customer be offline?", {}),
         ("Conflicting versions -> rule 2", Q_RESET, {}),
         ("Two separate questions -> rule 3", "Why is a VX-200 port disabled with E-4120? How do I turn it back on?", {}),
         ("Cost ceiling: same two-part question with the daily limit at $0 -> rule 3 downgraded", "Why is a VX-200 port disabled with E-4120? How do I turn it back on?", {"RAG_DAILY_LIMIT_USD": "0"}),
         ("Cost ceiling: a high-risk question is NOT downgraded", "How do I update firmware on a stack of three VX-200s, and how long will the customer be offline?", {"RAG_DAILY_LIMIT_USD": "0"})]
for title, q, env in cases:
    a, t = run(q, env=env)
    out += [f"## {title}", "", t]
(EV / "router_transcript.md").write_text("\n".join(out) + "\n")
print("evidence written")
