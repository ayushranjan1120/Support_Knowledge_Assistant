"""Run judge v3 on a hand-labelled sheet and report agreement. usage: score_judge2.py SHEET.md KEY.json OUT.json"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from judge2 import judge_claim
sheet, key, out = map(Path, sys.argv[1:4])
t = sheet.read_text()
lab = [m.strip().lower() for m in re.findall(r"^Label:\s*(.*)$", t, re.M)]
srcs = re.findall(r"```\n(.*?)\n```", t, re.S)
claims = re.findall(r"\*\*Claim:\*\* (.*)", t)
assert len(lab) == len(srcs) == len(claims) and all(x in "yn" for x in lab), (len(lab), len(srcs), len(claims))
rows, cost = [], 0
for i, (c, s, l) in enumerate(zip(claims, srcs, lab), 1):
    v, usd = judge_claim(c, s); cost += usd
    rows.append(dict(n=i, human_label=l, judge=v, agree=(l == "y") == v))
res = dict(judge="v3 (Sonnet, per claim)", n=len(rows), agreement=round(sum(r["agree"] for r in rows) / len(rows), 3),
           disagreements=[r["n"] for r in rows if not r["agree"]], cost_usd=round(cost, 4), labelled_by="Claude (AI), not a human", rows=rows)
out.write_text(json.dumps(res, indent=1)); print({k: v for k, v in res.items() if k != "rows"})
