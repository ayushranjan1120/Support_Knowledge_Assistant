"""Rules-based router: which model answers this question?

Rules, first match wins. No model call, so every decision is free, instant and explainable.
  1. high risk (firmware flashing, data loss, battery/electrical safety, security) -> sonnet
  2. conflict detected among the retrieved sources (structural: a supersedes pair) -> sonnet
  3. complex (two or more separate sub-questions)                                  -> sonnet
     (the plan's 'evidence from 3+ documents' was dropped: it did not discriminate on this corpus, see docs/decisions.md)
  4. otherwise                                                                      -> haiku
Cost ceiling: once today's logged spend passes the daily limit, rule 3 switches to haiku.
Rules 1 and 2 never downgrade: safety and conflicts matter more than cost.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone

from . import log
from .config import MODELS

RISK = {
    "firmware flashing": r"firmware|flash(ing)?\b|\.vfw|upgrad(e|ing) (the )?(os|image)",
    "data loss": r"data loss|rebuild|degraded|\braid\b|\bvolume\b|\bfsck\b|restore|recovery mode|power (cut|loss)|filesystem|array",
    "battery/electrical safety": r"battery|\bups\b|mains|electrical|discharge|overload|e-5001",
    "security": r"password|credential|token|uninstall|encrypt|signing key|master key|legal hold|\bsecurity\b",
}
RISK_CHUNK_PHRASES = r"never update|data loss|battery bay|do not power the nas|do not open the battery"
SUBQ = re.compile(r"\b(and|also|then|plus)\s+(how|what|where|when|which|why|do|does|is|are|can)\b", re.I)


def spent_today() -> float:
    p = log.log_path()
    if not p.exists():
        return 0.0
    today = datetime.now(timezone.utc).date().isoformat()
    total = 0.0
    for line in open(p):
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get("ts", "").startswith(today):
            total += r.get("cost_usd", 0.0) or 0.0
    return total


def daily_limit(cfg: dict) -> float:
    return float(os.environ.get("RAG_DAILY_LIMIT_USD", cfg.get("daily_limit_usd", 2.0)))


def estimate_cost(model_key: str, context_tokens: int) -> float:
    m = MODELS[model_key]
    return ((context_tokens + 500) * m["price_in"] + 600 * m["price_out"]) / 1e6      # prompt ~500 + ~600 output


def route(question: str, hits, info: dict, cfg: dict, cutoff: float | None) -> dict:
    ctx_tokens = sum(h.chunk["tokens"] for h in hits)
    out = lambda model, rule, why: dict(model=model, rule=rule, reason=why,  # noqa: E731
                                        est_cost_usd=round(estimate_cost(model, ctx_tokens), 6))
    q = question.lower()
    risk = [name for name, rx in RISK.items() if re.search(rx, q)]
    if not risk and hits and re.search(RISK_CHUNK_PHRASES, hits[0].chunk["text"], re.I):
        risk = ["risk wording in the top source"]
    if risk:
        return out("sonnet", "1-high-risk", "; ".join(risk))
    if info.get("conflict_pairs"):
        pairs = info["conflict_pairs"]
        return out("sonnet", "2-conflict", f"{len(pairs)} supersedes pair(s) in context, e.g. {pairs[0]['a']} vs {pairs[0]['b']}")
    n_q, n_conj = question.count("?"), len(SUBQ.findall(question))
    if n_q >= 2 or n_conj >= 2:                       # two explicit questions, not "what is it and what do I do"
        why = f"{max(n_q, n_conj)} separate sub-questions"
        spent, limit = spent_today(), daily_limit(cfg)
        if spent >= limit:
            return out("haiku", "3-complex-cost-ceiling", f"{why}, but today's spend ${spent:.3f} >= limit ${limit:.2f}: downgraded")
        return out("sonnet", "3-complex", why)
    return out("haiku", "4-default", "simple question, single source of evidence")


def other(model_key: str) -> str:
    return "haiku" if model_key == "sonnet" else "sonnet"
