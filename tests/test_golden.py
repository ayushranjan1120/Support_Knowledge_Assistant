"""The golden set's test split is frozen. If these fail, someone edited it."""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = [json.loads(line) for line in open(ROOT / "eval/golden.jsonl")]
man = json.load(open(ROOT / "eval/golden_manifest.json"))


def test_counts():
    assert len(rows) == 40
    assert Counter(r["split"] for r in rows) == {"dev": 25, "test": 15}
    assert Counter(r["type"] for r in rows) == man["by_type"]


def test_test_split_is_frozen():
    test = [r for r in rows if r["split"] == "test"]
    # same canonical form as eval/build_golden.py
    canon = [{k: v for k, v in r.items()} for r in test]
    digest = hashlib.sha256(json.dumps(sorted(canon, key=lambda r: r["id"]), sort_keys=True).encode()).hexdigest()
    assert digest == man["test_split_sha256_file"], "test split changed after it was frozen"


def test_unanswerable_have_no_sources():
    for r in rows:
        if not r["answerable"]:
            assert r["expected_sources"] == []
