"""End-to-end evaluation (paid). Runs the full pipeline, then a Haiku judge.

Judge: for every kept claim, is it fully supported by the chunk it cites (no outside knowledge)?
And which expected facts does the answer state? The judge and the answer model are from the
same family, which is a limitation. The judge is NOT validated until ~15 claims are hand-labelled.
"""
from __future__ import annotations

import json
import statistics as st
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "eval"))

JUDGE_SYSTEM = (
    "You are an evaluator. You will see an answer made of claims, each with the source it cites (the source's attributes and text, "
    "exactly as the answering model saw them), and a list of expected facts.\n"
    "For each claim decide if it is SUPPORTED: every factual statement in it is stated in, or is a direct paraphrase or "
    "simple consequence of, the cited source (its text or its attributes such as date and version). Use no outside knowledge. "
    "Rewording, merging two bullets of the same source, and attributing a statement to a ticket or a document are fine. "
    "A claim is NOT supported if it adds a fact, a number, a recommendation or an interpretation that the cited source does not contain.\n"
    "For each expected fact decide if the claims state it (the same meaning is enough).")
JUDGE_SCHEMA = {"type": "object", "properties": {
    "claims": {"type": "array", "items": {"type": "object", "properties": {"index": {"type": "integer"}, "supported": {"type": "boolean"}},
                                           "required": ["index", "supported"], "additionalProperties": False}},
    "facts": {"type": "array", "items": {"type": "object", "properties": {"index": {"type": "integer"}, "covered": {"type": "boolean"}},
                                          "required": ["index", "covered"], "additionalProperties": False}}},
    "required": ["claims", "facts"], "additionalProperties": False}


def render(c):
    return (f'<source id="{c["chunk_id"]}" document="{c["title"]}" type="{c["type"]}" version="{c.get("version") or "n/a"}" '
            f'date="{c.get("date") or "n/a"}">\n{c["text"]}\n</source>')


def judge(item, ans, chunks):
    from rag.llm import call
    if not ans["claims"]:
        return dict(claims=[], facts=[dict(index=i, covered=False) for i in range(len(item["expected_facts"]))]), 0.0
    cl = "\n".join(f"[claim {i}] {c['text']}\n  cited source:\n{render(chunks[c['chunk_id']])}" for i, c in enumerate(ans["claims"]))
    facts = "\n".join(f"[fact {i}] {f}" for i, f in enumerate(item["expected_facts"])) or "(none)"
    r = call("haiku", JUDGE_SYSTEM, f"{cl}\n\nExpected facts:\n{facts}", effort="medium", max_tokens=4000,
             output_format={"type": "json_schema", "schema": JUDGE_SCHEMA}, timeout=30)
    return json.loads(r.text), r.cost_usd


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else None


def cmd_e2e(a):
    from runner import load_golden
    from rag.pipeline import answer, get_retriever, warm_up
    from rag.retrieve import RANK, ROLE_MAX
    items = load_golden(a.split)
    if a.ids:
        items = [q for q in items if q["id"] in a.ids.split(",")]
    est = len(items) * (4000 * 0.10 + 600 * 0.50 + 3000 * 0.10 + 400 * 0.50) / 1e6
    print(f"{len(items)} questions on '{a.split}'. Estimated cost with Haiku answer+judge: ~${est:.3f} (cap check: $3 needs --yes)")
    if est > 3 and not a.yes:
        sys.exit("estimate above $3: re-run with --yes after asking the user")
    cold_ms = warm_up(a.version)
    if a.effort:
        get_retriever(a.version).config["effort"] = a.effort
    if a.thinking:
        get_retriever(a.version).config["thinking"] = a.thinking     # run-time override, the pipeline folder is untouched
    print(f"warm-up (model load) {cold_ms} ms, excluded from latency stats")
    chunks = {c["chunk_id"]: c for c in get_retriever(a.version).chunks}
    rows, total_cost = [], 0.0
    for it in items:
        ans = answer(it["question"], it["role"], version=a.version, model_key=a.model)
        j, jc = judge(it, ans, chunks)
        total_cost += ans["cost_usd"] + jc
        sup = {c["index"]: c["supported"] for c in j["claims"]}
        cov = {f["index"]: f["covered"] for f in j["facts"]}
        docs = {chunks[c["chunk_id"]]["doc_id"] for c in ans["claims"]}
        rows.append(dict(
            id=it["id"], type=it["type"], answerable=it["answerable"], role=it["role"], status=ans["status"], outcome=ans["outcome"],
            n_claims=len(ans["claims"]), n_rejected=len(ans["rejected_claims"]),
            n_supported=sum(bool(sup.get(i)) for i in range(len(ans["claims"]))),
            facts_covered=sum(bool(v) for v in cov.values()), n_facts=len(it["expected_facts"]),
            conflict_flagged=bool(ans["conflicts"]), conflict_expected=bool(it.get("conflict")),
            cited_docs=sorted(docs), leak=any(RANK[chunks[c["chunk_id"]]["access"]] > ROLE_MAX[it["role"]] for c in ans["claims"])
            or any(d in it.get("restricted_targets", []) for d in docs),
            latency_ms=ans["timing_ms"]["total"], llm_called="generate" in ans["timing_ms"], cost_usd=ans["cost_usd"],
            claims=[dict(text=c["text"], chunk_id=c["chunk_id"], quote=c["quote"], supported=bool(sup.get(i))) for i, c in enumerate(ans["claims"])],
            conflicts=ans["conflicts"], request_id=ans["request_id"],
            route_rule=(ans.get("route") or {}).get("rule"), model=ans.get("model"), degraded=ans.get("degraded")))
        print(f"{it['id']:4} {it['type']:12} {ans['status']:8} {ans['outcome']:28} claims={len(ans['claims'])} rej={len(ans['rejected_claims'])} {ans['timing_ms']['total']:.0f}ms")
    answered = [r for r in rows if r["outcome"] == "answered"]
    should_abstain = [r for r in rows if not r["answerable"]]
    should_answer = [r for r in rows if r["answerable"]]
    claims_total = sum(r["n_claims"] for r in rows)
    lat_llm = [r["latency_ms"] for r in rows if r["llm_called"]]
    conf = [r for r in rows if r["conflict_expected"]]
    ans_with_facts = [r for r in should_answer if r["n_facts"]]
    summ = dict(
        version=a.version, split=a.split, model=a.model, n=len(rows),
        groundedness=round(sum(r["n_supported"] for r in rows) / claims_total, 3) if claims_total else None,
        claims_judged=claims_total,
        hallucination_rate=dict(replies=sum(r["n_supported"] < r["n_claims"] for r in answered), of=len(answered)),
        missed_abstention=dict(count=sum(r["outcome"] == "answered" for r in should_abstain), of=len(should_abstain)),
        unnecessary_abstention=dict(count=sum(r["status"] == "unknown" for r in should_answer), of=len(should_answer)),
        fact_recall=round(st.mean(r["facts_covered"] / r["n_facts"] for r in ans_with_facts), 3) if ans_with_facts else None,
        conflict_flagged=dict(count=sum(r["conflict_flagged"] for r in conf), of=len(conf)),
        leaks=sum(r["leak"] for r in rows),
        citation_check=dict(proposed=claims_total + sum(r["n_rejected"] for r in rows), removed=sum(r["n_rejected"] for r in rows)),
        latency_ms_with_llm=dict(p50=pct(lat_llm, .5), p95=pct(lat_llm, .95), n=len(lat_llm)),
        latency_ms_all=dict(p50=pct([r["latency_ms"] for r in rows], .5), p95=pct([r["latency_ms"] for r in rows], .95)),
        cold_start_ms=cold_ms, cost_total_usd=round(total_cost, 4), cost_per_query_usd=round(total_cost / len(rows), 5),
        judge_validated=False)
    out = ROOT / "results" / f"{a.version}_e2e_{a.split}{a.tag}.json"
    summ["thinking"] = a.thinking
    out.write_text(json.dumps(dict(summary=summ, rows=rows), indent=1))
    print(json.dumps(summ, indent=1)); print("wrote", out)


def cmd_rejudge(a):
    """Re-run only the judge on saved answers (the answers stay fixed)."""
    from runner import load_golden
    from rag.pipeline import get_retriever
    path = ROOT / "results" / f"{a.version}_e2e_{a.split}{a.tag_file}.json"
    saved = json.loads(path.read_text())
    gold = {q["id"]: q for q in load_golden("all")}
    chunks = {c["chunk_id"]: c for c in get_retriever(a.version).chunks}
    cost = 0.0
    for r in saved["rows"]:
        ans = dict(claims=[dict(text=c["text"], chunk_id=c["chunk_id"]) for c in r["claims"]])
        j, jc = judge(gold[r["id"]], ans, chunks)
        cost += jc
        sup = {c["index"]: c["supported"] for c in j["claims"]}
        cov = {f["index"]: f["covered"] for f in j["facts"]}
        for i, c in enumerate(r["claims"]):
            c["supported"] = bool(sup.get(i))
        r["n_supported"] = sum(c["supported"] for c in r["claims"])
        r["facts_covered"] = sum(bool(v) for v in cov.values())
    rows = saved["rows"]
    answered = [r for r in rows if r["outcome"] == "answered"]
    total = sum(r["n_claims"] for r in rows)
    s = saved["summary"]
    s["groundedness"] = round(sum(r["n_supported"] for r in rows) / total, 3) if total else None
    s["hallucination_rate"] = dict(replies=sum(r["n_supported"] < r["n_claims"] for r in answered), of=len(answered))
    wf = [r for r in rows if r["answerable"] and r["n_facts"]]
    s["fact_recall"] = round(st.mean(r["facts_covered"] / r["n_facts"] for r in wf), 3) if wf else None
    s["judge_version"] = a.tag
    s["judge_validated"] = False
    path.write_text(json.dumps(saved, indent=1))
    print(f"re-judged {len(rows)} answers for ${cost:.4f}: groundedness={s['groundedness']} hallucination={s['hallucination_rate']} fact_recall={s['fact_recall']}")


def register(sub):
    q = sub.add_parser("rejudge")
    q.add_argument("--version", default="v1"); q.add_argument("--split", default="dev"); q.add_argument("--tag", default="judge-v2"); q.add_argument("--tag-file", dest="tag_file", default="")
    q.set_defaults(fn=cmd_rejudge)
    p = sub.add_parser("e2e")
    p.add_argument("--version", default="v1"); p.add_argument("--split", default="dev", choices=["dev", "test", "all"])
    p.add_argument("--model", default="haiku"); p.add_argument("--yes", action="store_true")
    p.add_argument("--thinking", default=None); p.add_argument("--tag", default="")
    p.add_argument("--ids", default=None); p.add_argument("--effort", default=None)
    p.set_defaults(fn=cmd_e2e)
