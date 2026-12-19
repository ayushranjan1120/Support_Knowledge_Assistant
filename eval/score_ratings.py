import re, json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "eval"
t = (R / "draft_ratings.md").read_text()
v = [m.strip().lower() for m in re.findall(r"^Rating:\s*(.*)$", t, re.M)]
ok = [x for x in v if x in ("accept", "edit", "reject")]
n = len(v)
if len(ok) != n:
    raise SystemExit(f"{n - len(ok)} of {n} ratings missing or invalid")
over = sum(x != "accept" for x in v)
res = dict(n=n, accept=v.count("accept"), edit=v.count("edit"), reject=v.count("reject"), override_rate=round(over / n, 3),
           note="Simulated: ratings by the project owner, not by support agents. n=10, so one draft moves the rate by 10 points.")
(R.parent / "results" / "override_rate.json").write_text(json.dumps(res, indent=1))
print(res)
