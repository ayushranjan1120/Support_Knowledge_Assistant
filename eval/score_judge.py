"""Agreement between the LLM judge and the owner's 15 hand labels (target >= 85%)."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]
key = json.load(open(R / "eval" / "judge_labelset_key.json"))
lab = [m.strip().lower() for m in re.findall(r"^Label:\s*(.*)$", (R / "eval" / "judge_labelset.md").read_text(), re.M)]
if len(lab) != len(key) or any(x not in ("y", "n") for x in lab):
    raise SystemExit(f"labels incomplete: {sum(x in ('y','n') for x in lab)} of {len(key)} filled")
agree = [(x == "y") == k["judge_supported"] for x, k in zip(lab, key)]
res = dict(n=len(key), agreement=round(sum(agree) / len(key), 3), disagreements=[k["n"] for k, a in zip(key, agree) if not a],
           judge_says_supported_owner_says_not=sum(k["judge_supported"] and x == "n" for x, k in zip(lab, key)),
           judge_says_not_owner_says_supported=sum((not k["judge_supported"]) and x == "y" for x, k in zip(lab, key)))
(R / "results" / "judge_agreement.json").write_text(json.dumps(res, indent=1))
print(res)
