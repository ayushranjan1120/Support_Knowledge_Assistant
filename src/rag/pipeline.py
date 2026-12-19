"""End-to-end answer: filter -> retrieve -> cutoff -> route -> model -> citation check -> log.

Fallbacks (design 5.7). Every degraded reply says so in the result and in the log.
  re-ranker fails or times out : fused ranking, scored against its own cutoff
  dense index fails            : keyword search only (re-ranker still applies if it works)
  selected model fails         : the other router model, once
  both models fail             : no generated text; top passages verbatim, "AI draft unavailable"
The access filter runs inside retrieval, so it applies on every path.
"""
from __future__ import annotations

import time

from . import log
from .generate import check_citations, generate
from .llm import LLMUnavailable
from .retrieve import Retriever
from .router import other, route
from .versions import PIPELINES, active_version

_cache: dict[str, Retriever] = {}


def get_retriever(version: str) -> Retriever:
    if version not in _cache:
        _cache[version] = Retriever(version)
    return _cache[version]


def warm_up(version: str | None = None, role: str = "l1") -> float:
    """Load the retriever and the models so measured latency excludes the one-off load."""
    t = time.perf_counter()
    get_retriever(version or active_version()).search("warm up", role, 1)
    return round((time.perf_counter() - t) * 1000, 1)


def confidence_label(top: float | None, cutoff: float | None, scored_with: str = "") -> str:
    """Display bands: how far the top score is above the cutoff, relative to the score scale. Not a probability."""
    if top is None or cutoff is None:
        return "unknown"
    scale = {"reranker": 1.0, "dense": 0.1, "hybrid": 0.002, "bm25": 3.0}.get(scored_with, 1.0)
    m = (top - cutoff) / scale
    return "low" if m < 0.5 else "medium" if m < 2.0 else "high"


def _src(h):
    c = h.chunk
    return dict(chunk_id=c["chunk_id"], doc_id=c["doc_id"], title=c["title"], section=c["section"],
                version=c.get("version"), score=None if h.score is None else round(h.score, 4),
                **({"pulled_in": True} if h.extra.get("pulled_in") else {}))


def answer(question: str, role: str, *, version: str | None = None, model_key: str = "auto",
           faults: tuple = (), do_log: bool = True) -> dict:
    version = version or active_version()                     # read on every request: switching needs no restart
    r = get_retriever(version)
    cfg = r.config
    prompt = (PIPELINES / version / cfg["prompt"]).read_text()
    faults = tuple(faults)
    rec: dict = dict(request_id=log.new_request_id(), version=version, role=role, question=question, model=None,
                     route=None, rule=None, fallback_path=[], faults=list(faults), timing_ms={})
    t_all = time.perf_counter()

    t = time.perf_counter()
    hits, info = r.search_ex(question, role, cfg["top_k"], faults)
    rec["timing_ms"]["retrieve"] = round((time.perf_counter() - t) * 1000, 1)
    rec["timing_ms"].update({f"retrieve_{k}": v for k, v in info["timing_ms"].items()})
    rec["sources"] = [_src(h) for h in hits]
    rec["conflict_pairs"], rec["detected"] = info["conflict_pairs"], info["detected"]
    rec["fallback_path"] += info["degraded"]
    top, scored_with = info["top_score"], info["scored_with"]
    cutoff = (cfg.get("cutoffs") or {}).get(scored_with, cfg["cutoff"] if scored_with in ("reranker", "dense") else None)
    rec["confidence"] = dict(top_score=None if top is None else round(top, 4), cutoff=cutoff, scored_with=scored_with,
                             label=confidence_label(top, cutoff, scored_with))

    out = dict(status="unknown", claims=[], conflicts=[], rejected_claims=[], passages=[], outcome=None, sources=rec["sources"],
               degraded=list(info["degraded"]), draft_unavailable=False, route=None)
    if not hits or (cutoff is not None and top < cutoff):
        out["outcome"] = "abstained_below_cutoff"
    else:
        if model_key == "auto":
            rt = route(question, hits, info, cfg, cutoff)
        else:
            rt = dict(model=model_key, rule="forced", reason=f"model forced to {model_key}", est_cost_usd=None)
        rec["route"], rec["rule"], rec["route_reason"], rec["est_cost_usd"] = rt["model"], rt["rule"], rt["reason"], rt["est_cost_usd"]
        out["route"] = rt
        done = False
        for n, mk in enumerate((rt["model"], other(rt["model"]))):
            fail = "llm-all" in faults or ("llm-primary" in faults and n == 0)
            try:
                t = time.perf_counter()
                parsed, res, ctx = generate(question, hits, prompt, cfg, mk, info["conflict_pairs"], inject_fault=fail)
                rec["timing_ms"]["generate"] = round((time.perf_counter() - t) * 1000, 1)
                t = time.perf_counter()
                kept, rejected, conflicts = check_citations(parsed, ctx)
                rec["timing_ms"]["citation_check"] = round((time.perf_counter() - t) * 1000, 1)
                rec["model"] = mk
                rec["tokens"] = dict(input=res.input_tokens, output=res.output_tokens)
                rec["cost_usd"] = round(res.cost_usd, 6)
                rec["stop_reason"], rec["parse_error"] = res.stop_reason, bool(parsed.get("_parse_error"))
                rec["context_chunks"] = [h.chunk["chunk_id"] for h in ctx]
                rec["citation_check"] = dict(kept=len(kept), rejected=len(rejected))
                status = parsed.get("status", "unknown")
                if not kept:
                    status = "unknown"                          # nothing survived the check: say so
                elif status == "unknown":
                    status = "partial"
                out.update(status=status, claims=kept, conflicts=conflicts, rejected_claims=rejected, model=mk,
                           outcome="answered" if kept else ("abstained_model_unknown" if not rejected else "abstained_no_valid_citation"))
                done = True
                break
            except LLMUnavailable as e:
                rec["fallback_path"].append(f"llm_{'primary' if n == 0 else 'secondary'}_failed:{mk}:{e}")
        if not done:                                            # both models down: extractive, no generated text
            keep = [h for h in hits if h.score is not None and (cutoff is None or h.score >= cutoff)][:3]
            out.update(status="extractive", outcome="degraded_extractive", draft_unavailable=True,
                       passages=[dict(chunk_id=h.chunk["chunk_id"], title=h.chunk["title"], section=h.chunk["section"],
                                      text=h.chunk["body"]) for h in keep])
            rec["fallback_path"].append("extractive_passages")
        elif len(rec["fallback_path"]) > len(info["degraded"]):
            out["degraded"].append("model_fallback")
    out["degraded"] += [f for f in rec["fallback_path"] if f not in out["degraded"]]
    rec["timing_ms"]["total"] = round((time.perf_counter() - t_all) * 1000, 1)
    rec["status"], rec["outcome"] = out["status"], out["outcome"]
    rec["degraded"] = bool(out["degraded"])
    rec["claims"] = [dict(chunk_id=c["chunk_id"]) for c in out["claims"]]
    out["request_id"], out["version"], out["confidence"] = rec["request_id"], version, rec["confidence"]
    out["timing_ms"], out["cost_usd"] = rec["timing_ms"], rec.get("cost_usd", 0.0)
    if do_log:
        log.write(rec)
    return out
