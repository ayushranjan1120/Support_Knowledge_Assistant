"""Build eval/draft_ratings.md: 10 real drafts (v2, test split, answered) for the user to rate accept / edit / reject.
The rating is SIMULATED agent review by the project owner, not real agents. Scoring: eval/score_ratings.py"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
gold = {q["id"]: q for q in map(json.loads, open(ROOT / "eval" / "golden.jsonl"))}
rows = [r for r in json.load(open(ROOT / "results" / "v2_e2e_test.json"))["rows"] if r["claims"]]
rows += [r for r in json.load(open(ROOT / "results" / "v2_e2e_dev_policy_auto.json"))["rows"] if r["claims"] and r["id"] not in {x["id"] for x in rows}]
rows = rows[:10]
L = ["# Rate 10 drafts (simulated agent review)", "",
     "Imagine you are the L1/L2 agent about to send this to a customer. For each draft write `accept` (send as is), `edit` (needs a fix first) or `reject` (do not use) after `Rating:`.",
     "You only see the draft and the question, not the answer key. Tell me when done.", ""]
key = {}
for i, r in enumerate(rows, 1):
    q = gold[r["id"]]
    L += [f"## {i}. Question (role {q['role']}): {q['question']}", ""]
    for c in r["claims"]:
        L.append(f"- {c['text']}  `[{c['chunk_id']}]`")
    for c in r["conflicts"]:
        L.append(f"- CONFLICT FLAGGED: {c['description']}")
    L += ["", "Rating: ", ""]
    key[i] = r["id"]
(ROOT / "eval" / "draft_ratings.md").write_text("\n".join(L))
(ROOT / "eval" / "draft_ratings_key.json").write_text(json.dumps(key))
print(len(rows), "drafts written")
