"""Context assembly, grounded generation, and the citation check done in code.

The model returns claims, each with a chunk id and a verbatim quote. Code then verifies
that the chunk id was in the context and that the quote really appears in that chunk.
A claim that fails is removed; if none survive the answer becomes "unknown". The model
cannot switch this off, because it runs after the model has finished.
What it cannot prove: a real quote may still not support the claim (the judge covers that).
"""
from __future__ import annotations

import json
import re

from .chunk import count_tokens
from .llm import LLMResult, call

SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["answered", "partial", "unknown"]},
        "claims": {"type": "array", "items": {
            "type": "object",
            "properties": {"text": {"type": "string"}, "chunk_id": {"type": "string"}, "quote": {"type": "string"}},
            "required": ["text", "chunk_id", "quote"], "additionalProperties": False}},
        "conflicts": {"type": "array", "items": {
            "type": "object",
            "properties": {"description": {"type": "string"}, "chunk_ids": {"type": "array", "items": {"type": "string"}}},
            "required": ["description", "chunk_ids"], "additionalProperties": False}},
    },
    "required": ["status", "claims", "conflicts"], "additionalProperties": False,
}
FORMAT = {"type": "json_schema", "schema": SCHEMA}
MIN_QUOTE_CHARS = 12


def assemble_context(hits, budget: int, reserve: float):
    """Fill the token budget. The top source's chunks get up to `reserve` of it first;
    whatever it does not use goes to the other sources. Chunks that do not fit are skipped, never cut."""
    if not hits:
        return []
    top_doc = hits[0].chunk["doc_id"]
    chosen, used = [], 0
    top_cap = int(budget * reserve)
    for h in hits:                                         # pass 1: top source, up to its reserve
        if h.chunk["doc_id"] == top_doc and used + h.chunk["tokens"] <= top_cap:
            chosen.append(h); used += h.chunk["tokens"]
    for h in hits:                                         # pass 2: everything else with the remaining budget
        if h not in chosen and used + h.chunk["tokens"] <= budget:
            chosen.append(h); used += h.chunk["tokens"]
    return sorted(chosen, key=lambda h: h.rank)


def render_sources(hits) -> str:
    blocks = []
    for h in hits:
        c = h.chunk
        attrs = f'id="{c["chunk_id"]}" document="{c["title"]}" type="{c["type"]}" version="{c.get("version") or "n/a"}" date="{c.get("date") or "n/a"}"'
        blocks.append(f"<source {attrs}>\n{c['text']}\n</source>")
    return "<sources>\n" + "\n".join(blocks) + "\n</sources>"


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())


def check_citations(parsed: dict, hits):
    """Return (kept_claims, rejected_claims[with reason], kept_conflicts)."""
    by_id = {h.chunk["chunk_id"]: h.chunk for h in hits}
    norm_text = {cid: _norm(c["text"]) for cid, c in by_id.items()}
    kept, rejected = [], []
    for cl in parsed.get("claims", []):
        cid, quote = cl.get("chunk_id", ""), cl.get("quote", "")
        if cid not in by_id:
            rejected.append({**cl, "reason": "chunk_id not in context"})
        elif len(quote.strip()) < MIN_QUOTE_CHARS:
            rejected.append({**cl, "reason": "quote too short"})
        elif _norm(quote) not in norm_text[cid]:
            rejected.append({**cl, "reason": "quote not found in chunk"})
        else:
            kept.append(cl)
    conflicts = [c for c in parsed.get("conflicts", []) if c.get("chunk_ids") and all(i in by_id for i in c["chunk_ids"])]
    return kept, rejected, conflicts


def generate(question: str, hits, system_prompt: str, config: dict, model_key: str, conflict_pairs=(), inject_fault: bool = False):
    """One grounded model call. Returns (parsed_json, LLMResult, context_hits)."""
    ctx = assemble_context(hits, config["evidence_budget"], config["top_source_reserve"])
    hint = ""
    in_ctx = {h.chunk["chunk_id"] for h in ctx}
    pairs = [p for p in conflict_pairs if p["a"] in in_ctx and p["b"] in in_ctx]
    if pairs:   # system-generated, structural: one document supersedes the other
        hint = "\n\nSystem note (not part of any source): " + "; ".join(
            f"{p['a']} and {p['b']} are the same section of an older and a newer version of one document" for p in pairs) + \
            ". If they differ, lead with the newer one, flag the conflict, and cite both."
    user = f"{render_sources(ctx)}{hint}\n\nQuestion from the support agent: {question}"
    mode = (config.get("thinking_by_model") or {}).get(model_key) or config.get("thinking")
    th = {"type": mode} if mode else None
    res: LLMResult = call(model_key, system_prompt, user, effort=config.get("effort", "low"), output_format=FORMAT, thinking=th, inject_fault=inject_fault)
    try:
        parsed = json.loads(res.text)
    except json.JSONDecodeError:
        parsed = {"status": "unknown", "claims": [], "conflicts": [], "_parse_error": True}
    return parsed, res, ctx
