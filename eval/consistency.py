"""Consistency: 5 answerable dev questions x 3 runs on v2 (no temperature control on Claude 5.5, so this is measured).
A question is consistent if all runs give the same status and the same set of cited source documents."""
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ["RAG_LOG"] = str(ROOT / "evidence" / "consistency_queries.jsonl")
from rag.pipeline import answer, warm_up
qs = [q for q in map(json.loads, open(ROOT / "eval" / "golden.jsonl")) if q["split"] == "dev" and q["answerable"]]
pick = []
for t in ("exact", "paraphrase", "multi", "conflict", "exact"):
    c = next(q for q in qs if q["type"] == t and q not in pick)
    pick.append(c)
warm_up()
rows = []
for q in pick:
    runs = []
    for _ in range(3):
        a = answer(q["question"], q["role"], version="v2")
        runs.append(dict(status=a["status"], docs=sorted({c["chunk_id"].split("#")[0] for c in a["claims"]}), n=len(a["claims"])))
    same = all(r["status"] == runs[0]["status"] and r["docs"] == runs[0]["docs"] for r in runs)
    j = [len(set(a["docs"]) & set(b["docs"])) / max(1, len(set(a["docs"]) | set(b["docs"]))) for i, a in enumerate(runs) for b in runs[i + 1:]]
    rows.append(dict(id=q["id"], type=q["type"], question=q["question"], runs=runs, consistent=same, mean_doc_jaccard=round(sum(j) / len(j), 3)))
    print(q["id"], q["type"], "consistent" if same else "DIFFERENT", [r["status"] for r in runs], [r["docs"] for r in runs], flush=True)
res = dict(version="v2", questions=len(rows), runs_each=3, consistent=sum(r["consistent"] for r in rows), rows=rows)
(ROOT / "results" / "v2_consistency.json").write_text(json.dumps(res, indent=1))
print(f"{res['consistent']}/{res['questions']} consistent")
