"""Evaluation runner.

    retrieval  free: retrieval metrics + abstention at the version's cutoff
    cutoff     free: sweep thresholds on the DEV split, weighted by decision D1 (a wrong answer is worse)
    e2e        paid: full pipeline + judge (prints a cost estimate first)

Never tune on the test split: tuning commands refuse --split test.
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

MISS_WEIGHT = 3.0        # D1: answering something we should not have costs 3x an unnecessary "I don't know"


def load_golden(split: str):
    return [q for q in map(json.loads, open(ROOT / "eval" / "golden.jsonl")) if split == "all" or q["split"] == split]


PATH_OVERRIDES = {"reranker": {}, "hybrid": dict(reranker=None), "bm25": dict(search="bm25", reranker=None, conflict_detection=False),
                  "dense": dict(search="dense", reranker=None, conflict_detection=False)}


def retrieval_rows(version: str, split: str, k: int = 5, path: str = "reranker"):
    from rag.retrieve import Retriever
    r = Retriever(version, PATH_OVERRIDES[path] if path != "reranker" or version != "v1" else {})
    rows = []
    for q in load_golden(split):
        hits = r.search(q["question"], q["role"], k)
        docs = [h.chunk["doc_id"] for h in hits]
        groups = q["expected_sources"]
        union = {d for g in groups for d in g}
        row = dict(id=q["id"], type=q["type"], answerable=q["answerable"], role=q["role"], split=q["split"],
                   top_score=hits[0].score if hits else None, docs=docs, chunk_ids=[h.chunk["chunk_id"] for h in hits])
        if groups:
            hit_groups = [any(d in g for d in docs) for g in groups]
            row["recall"] = sum(hit_groups) / len(groups)
            row["precision"] = sum(d in union for d in docs) / max(1, len(docs))
            first = next((i for i, d in enumerate(docs, 1) if d in union), None)
            row["rr"] = 1 / first if first else 0.0
        # leakage: nothing above the role, nothing in restricted_targets, ever
        from rag.retrieve import RANK, ROLE_MAX
        row["leak"] = any(RANK[h.chunk["access"]] > ROLE_MAX[q["role"]] for h in hits) or \
            any(d in q.get("restricted_targets", []) for d in docs)
        rows.append(row)
    return rows


def summarise(rows, cutoff):
    ans = [r for r in rows if r["answerable"]]
    out = dict(n=len(rows), n_answerable=len(ans),
               recall_at_5=round(st.mean(r["recall"] for r in ans), 3) if ans else None,
               precision_at_5=round(st.mean(r["precision"] for r in ans), 3) if ans else None,
               mrr=round(st.mean(r["rr"] for r in ans), 3) if ans else None, leaks=sum(r["leak"] for r in rows))
    by = defaultdict(list)
    for r in ans:
        by[r["type"]].append(r)
    out["by_type"] = {t: dict(n=len(v), recall_at_5=round(st.mean(x["recall"] for x in v), 3),
                              precision_at_5=round(st.mean(x["precision"] for x in v), 3)) for t, v in sorted(by.items())}
    if cutoff is not None:
        out["abstention_at_cutoff"] = dict(
            cutoff=cutoff,
            missed=sum(1 for r in rows if not r["answerable"] and r["top_score"] is not None and r["top_score"] >= cutoff),
            n_should_abstain=sum(1 for r in rows if not r["answerable"]),
            unnecessary=sum(1 for r in rows if r["answerable"] and (r["top_score"] is None or r["top_score"] < cutoff)),
            n_should_answer=len(ans))
    return out


def cmd_retrieval(a):
    from rag.versions import PIPELINES
    cfg = json.loads((PIPELINES / a.version / "config.json").read_text())
    rows = retrieval_rows(a.version, a.split)
    res = dict(version=a.version, split=a.split, config=cfg, summary=summarise(rows, cfg["cutoff"]), rows=rows)
    out = ROOT / "results" / f"{a.version}_retrieval_{a.split}.json"
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res["summary"], indent=1)); print("wrote", out)


def cmd_cutoff(a):
    if a.split != "dev":
        sys.exit("refusing: cutoffs are tuned on the dev split only")
    rows = retrieval_rows(a.version, "dev", path=a.path)
    tops = [(r["top_score"], r["answerable"]) for r in rows if r["top_score"] is not None]
    # thresholds sit midway between neighbouring observed scores, so the sweep works for any score scale
    vals = sorted({s_ for s_, _ in tops})
    grid = [vals[0] - 1e-3] + [(x + y) / 2 for x, y in zip(vals, vals[1:])] + [vals[-1] + 1e-3]
    curve = []
    for t in grid:
        missed = sum(1 for s_, ans in tops if not ans and s_ >= t)
        unnec = sum(1 for s_, ans in tops if ans and s_ < t)
        curve.append(dict(cutoff=round(t, 4), missed_abstain=missed, unnecessary_abstain=unnec, loss=MISS_WEIGHT * missed + unnec))
    best = min(c["loss"] for c in curve)
    tied = [c["cutoff"] for c in curve if c["loss"] == best]
    lo = max([s_ for s_, ans in tops if not ans and s_ < tied[0]] or [vals[0]])
    hi = min([s_ for s_, ans in tops if ans and s_ >= tied[-1]] or [vals[-1]])
    chosen = round((tied[0] + tied[-1]) / 2, 4)
    res = dict(version=a.version, split="dev", weights=dict(missed=MISS_WEIGHT, unnecessary=1.0), chosen=chosen,
               tied_range=[tied[0], tied[-1]], n_answerable=sum(1 for _, x in tops if x),
               n_unanswerable=sum(1 for _, x in tops if not x),
               score_stats=dict(answerable=sorted(round(s, 3) for s, x in tops if x),
                                unanswerable=sorted(round(s, 3) for s, x in tops if not x)), curve=curve)
    (ROOT / "results" / f"{a.version}_cutoff_curve{'' if a.path == 'reranker' else '_' + a.path}.json").write_text(json.dumps(res, indent=1))
    print(f"loss-minimising range {tied[0]}..{tied[-1]}, chosen {chosen} (best loss {best})")
    print("answerable top-1 scores  :", res["score_stats"]["answerable"])
    print("unanswerable top-1 scores:", res["score_stats"]["unanswerable"])
    if a.apply:
        from rag.versions import set_cutoff
        set_cutoff(a.version, chosen, a.path)
        print("applied cutoff", chosen, "to", a.version)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("retrieval", cmd_retrieval), ("cutoff", cmd_cutoff)):
        p = sub.add_parser(name)
        p.add_argument("--version", default="v1"); p.add_argument("--split", default="dev", choices=["dev", "test", "all"])
        if name == "cutoff":
            p.add_argument("--apply", action="store_true"); p.add_argument("--path", default="reranker", choices=list(PATH_OVERRIDES))
        p.set_defaults(fn=fn)
    from importlib import import_module  # e2e is added below once the judge exists
    try:
        e2e = import_module("e2e")
        e2e.register(sub)
    except ModuleNotFoundError:
        pass
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
