"""Re-score every kept claim in the saved e2e results with judge v3 (per claim, Sonnet). Answers stay fixed."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "eval"))
from judge2 import judge_claim
chunks = {}
for v in ("v1", "v2"):
    for l in open(ROOT / "pipelines" / v / "chunks.jsonl"):
        c = json.loads(l); chunks[c["chunk_id"]] = c.get("text") or c.get("body")
out, cost = {}, 0.0
for v in ("v1", "v2"):
    for s in ("dev", "test"):
        f = ROOT / "results" / f"{v}_e2e_{s}.json"
        rows = json.load(open(f))["rows"]
        tot = sup = 0; bad_replies = ans = 0
        for r in rows:
            if not r["claims"]: continue
            ans += 1; ok_all = True
            for c in r["claims"]:
                j, usd = judge_claim(c["text"], chunks[c["chunk_id"]]); cost += usd
                tot += 1; sup += j; ok_all &= j
            bad_replies += (not ok_all)
        out[f"{v}_{s}"] = dict(claims=tot, supported=sup, groundedness=round(sup / tot, 3), replies_with_unsupported=bad_replies, answered_replies=ans)
        print(v, s, out[f"{v}_{s}"], flush=True)
out["cost_usd"] = round(cost, 3)
(ROOT / "results" / "judge_v3_rejudge.json").write_text(json.dumps(out, indent=1))
