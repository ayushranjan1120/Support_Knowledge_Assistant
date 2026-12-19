"""Ablation on the DEV split only: one change at a time, free (no model calls).

Reports per configuration: Recall@5, Precision@5, MRR, recall by source type, how well the top
score separates answerable from unanswerable questions (AUC, and the best D1-weighted cutoff),
and warm latency per query. Writes results/ablation_dev.{json,md}.
"""
import json
import statistics as st
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "eval"))
from runner import MISS_WEIGHT, load_golden  # noqa: E402
from rag.retrieve import RANK, ROLE_MAX, Retriever  # noqa: E402

BASE = dict(candidates=30, rerank_candidates=20, rrf_k=60, top_k=5)
CONFIGS = [
    ("A0 dense bge-small (= v1)", dict(embedding="bge-small", search="dense", reranker=None, metadata_boost=False, conflict_detection=False)),
    ("A1 dense e5-small", dict(embedding="e5-small", search="dense", reranker=None, metadata_boost=False, conflict_detection=False)),
    ("A2 BM25 only", dict(embedding="bge-small", search="bm25", reranker=None, metadata_boost=False, conflict_detection=False)),
    ("A3 hybrid bge-small (RRF)", dict(embedding="bge-small", search="hybrid", reranker=None, metadata_boost=False, conflict_detection=False)),
    ("A3e hybrid e5-small (RRF)", dict(embedding="e5-small", search="hybrid", reranker=None, metadata_boost=False, conflict_detection=False)),
    ("A4 A3 + cross-encoder", dict(embedding="bge-small", search="hybrid", reranker=True, metadata_boost=False, conflict_detection=False)),
    ("A5 A4 + product/version boost", dict(embedding="bge-small", search="hybrid", reranker=True, metadata_boost=True, conflict_detection=False)),
    ("A6 A5 + conflict pull-in (= v2)", dict(embedding="bge-small", search="hybrid", reranker=True, metadata_boost=True, conflict_detection=True)),
]
TYPE_OF = lambda d: d.split("-")[0]  # noqa: E731   MAN / RN / WIKI / TKT


def auc(pos, neg):
    if not pos or not neg:
        return None
    return round(sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg)), 3)


def best_cutoff(tops):
    """tops: [(score, answerable)]. Minimise D1-weighted loss over observed scores."""
    best = None
    for t in sorted({s for s, _ in tops}) + [max(s for s, _ in tops) + 1e-9]:
        missed = sum(1 for s, a in tops if not a and s >= t)
        unnec = sum(1 for s, a in tops if a and s < t)
        loss = MISS_WEIGHT * missed + unnec
        if best is None or loss < best[0] or (loss == best[0] and t > best[1]):
            best = (loss, t, missed, unnec)
    return dict(cutoff=round(best[1], 4), missed=best[2], unnecessary=best[3])


def evaluate(r: Retriever, items, k=5, final_k=None):
    rows, lat = [], []
    for q in items:
        t = time.perf_counter()
        hits, info = r.search_ex(q["question"], q["role"], k)
        lat.append((time.perf_counter() - t) * 1000)
        top5 = hits[:k]
        ctx_docs = [h.chunk["doc_id"] for h in hits]
        docs5 = [h.chunk["doc_id"] for h in top5]
        groups, union = q["expected_sources"], {d for g in q["expected_sources"] for d in g}
        row = dict(id=q["id"], type=q["type"], answerable=q["answerable"], top=info["top_score"], docs=ctx_docs,
                   leak=any(RANK[h.chunk["access"]] > ROLE_MAX[q["role"]] for h in hits)
                   or any(d in q.get("restricted_targets", []) for d in ctx_docs))
        if groups:
            row["recall5"] = sum(any(d in g for d in docs5) for g in groups) / len(groups)
            row["recall_ctx"] = sum(any(d in g for d in ctx_docs) for g in groups) / len(groups)
            row["precision5"] = sum(d in union for d in docs5) / max(1, len(docs5))
            first = next((i for i, d in enumerate(docs5, 1) if d in union), None)
            row["rr"] = 1 / first if first else 0.0
            row["by_src"] = {t_: any(d in union and TYPE_OF(d) == t_ for d in docs5) for t_ in {TYPE_OF(d) for d in union}}
        rows.append(row)
    ans = [x for x in rows if x["answerable"]]
    tops = [(x["top"], x["answerable"]) for x in rows if x["top"] is not None]
    by_src = {}
    for x in ans:
        for t_, ok in x["by_src"].items():
            by_src.setdefault(t_, []).append(ok)
    by_type = {}
    for x in ans:
        by_type.setdefault(x["type"], []).append(x)
    return dict(
        recall5=round(st.mean(x["recall5"] for x in ans), 3), recall_ctx=round(st.mean(x["recall_ctx"] for x in ans), 3),
        precision5=round(st.mean(x["precision5"] for x in ans), 3), mrr=round(st.mean(x["rr"] for x in ans), 3),
        recall_by_source={t_: round(sum(v) / len(v), 3) for t_, v in sorted(by_src.items())},
        recall_by_type={t_: round(st.mean(y["recall5"] for y in v), 3) for t_, v in sorted(by_type.items())},
        exact_mrr=round(st.mean(y["rr"] for y in by_type["exact"]), 3),
        auc=auc([s for s, a in tops if a], [s for s, a in tops if not a]), best_cutoff=best_cutoff(tops),
        leaks=sum(x["leak"] for x in rows), latency_ms=dict(p50=round(st.median(lat), 1), p95=round(sorted(lat)[int(.95 * len(lat))], 1)),
        rows=rows)


def main():
    items = load_golden("dev")
    print(f"{len(items)} dev questions")
    out = {}
    for name, ov in CONFIGS:
        r = Retriever("v1", {**BASE, **ov})
        r.search_ex("warm up", "l1", 5)                                   # load models once; excluded from timing
        res = evaluate(r, items)
        out[name] = dict(config={**BASE, **ov}, **res)
        print(f"{name:34} R@5={res['recall5']} ctx={res['recall_ctx']} P@5={res['precision5']} MRR={res['mrr']} exactMRR={res['exact_mrr']} "
              f"AUC={res['auc']} cut={res['best_cutoff']} p50={res['latency_ms']['p50']}ms leaks={res['leaks']}")
    # candidate-count and rerank-candidate sweeps on the hybrid pipeline
    sweeps = {"candidates_recall": {}, "rerank_candidates": {}, "top_k": {}}
    for n in (5, 10, 20, 30, 50):
        r = Retriever("v1", {**BASE, **CONFIGS[3][1], "candidates": n, "top_k": n})
        sweeps["candidates_recall"][n] = round(st.mean(
            sum(any(h.chunk["doc_id"] in g for h in r.search(q["question"], q["role"], n)) for g in q["expected_sources"]) / len(q["expected_sources"])
            for q in items if q["expected_sources"]), 3)
    for n in (10, 20, 30):
        r = Retriever("v1", {**BASE, **CONFIGS[5][1], "rerank_candidates": n})
        r.search_ex("warm up", "l1", 5)
        res = evaluate(r, items)
        sweeps["rerank_candidates"][n] = dict(recall5=res["recall5"], mrr=res["mrr"], p50_ms=res["latency_ms"]["p50"], p95_ms=res["latency_ms"]["p95"])
    r = Retriever("v1", {**BASE, **CONFIGS[7][1]})
    for k in (3, 5, 8):
        res = evaluate(r, items, k=k)
        sweeps["top_k"][k] = dict(recall5=res["recall5"], precision=res["precision5"])
    out["_sweeps"] = sweeps
    print(json.dumps(sweeps, indent=1))
    (ROOT / "results" / "ablation_dev.json").write_text(json.dumps(out, indent=1))
    L = ["# Ablation (dev split, retrieval only)", "", "Each row adds or swaps one thing. n=25 dev questions (16 answerable), so differences of one question are noise.", "",
         "| Config | Recall@5 | Recall@ctx | Precision@5 | MRR | exact-code MRR | AUC answerable vs not | best cutoff: missed / unnecessary | p50 ms |", "|---|---|---|---|---|---|---|---|---|"]
    for name, _ in CONFIGS:
        x = out[name]
        L.append(f"| {name} | {x['recall5']} | {x['recall_ctx']} | {x['precision5']} | {x['mrr']} | {x['exact_mrr']} | {x['auc']} | "
                 f"{x['best_cutoff']['missed']} / {x['best_cutoff']['unnecessary']} | {x['latency_ms']['p50']} |")
    L += ["", "Recall@ctx counts chunks pulled in by conflict handling as well as the top 5.", "", "## Recall by source type of the expected document (top 5)", "",
          "| Config | " + " | ".join(["MAN", "RN", "WIKI", "TKT"]) + " |", "|---|---|---|---|---|"]
    for name, _ in CONFIGS:
        s = out[name]["recall_by_source"]
        L.append(f"| {name} | " + " | ".join(str(s.get(t_, '-')) for t_ in ["MAN", "RN", "WIKI", "TKT"]) + " |")
    L += ["", "## Sweeps", "", f"- Recall of the hybrid candidate set by N: {sweeps['candidates_recall']}",
          f"- Re-ranker candidates: {sweeps['rerank_candidates']}", f"- top_k: {sweeps['top_k']}"]
    (ROOT / "results" / "ablation_dev.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
