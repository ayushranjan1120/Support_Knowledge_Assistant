"""Judge v3: one claim at a time, Sonnet, strict rubric. Validated against hand labels (eval/score_judge2.py)."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from rag.llm import call

SYSTEM = (
    "You check one claim against one source. Use only the source text (and its attributes) and no outside knowledge.\n"
    "Split the claim into its separate factual statements. Answer supported=true only if EVERY statement is stated in the source, "
    "or is a direct paraphrase of it. The bracketed header line (product, version, document, section) and the document id prefix (TKT = a past ticket, WIKI = a wiki page, MAN = a manual, RN = release notes) are part of the source, so statements about version, product or kind of document are supported by them. A short gloss that only restates the evident purpose of a stated step (for example 'to see how old the battery is' for checking an install date) is not a new fact. Ordering and sequencing words ('first', 'then', 'if the problem persists', 'if the cable is correct') are presentation: ignore them when the "
    "source lists those steps in that order. Do not mark a claim unsupported only because of such a word. "
    " Answer supported=false if ANY statement is missing from this source (even if it is true elsewhere), if a number, "
    "limit, recommendation, cause or interpretation is added, or if the claim attaches a condition or purpose the source does not "
    "give (for example saying a step applies 'before changing settings' when the source lists it under a different heading).")
SCHEMA = {"type": "object", "properties": {"statements": {"type": "array", "items": {"type": "object", "properties": {
    "statement": {"type": "string"}, "in_source": {"type": "boolean"}}, "required": ["statement", "in_source"], "additionalProperties": False}},
    "supported": {"type": "boolean"}}, "required": ["statements", "supported"], "additionalProperties": False}


def judge_claim(claim, source_text):
    r = call("sonnet", SYSTEM, f"<source>\n{source_text}\n</source>\n\nClaim: {claim}", effort="medium", max_tokens=3000,
             output_format={"type": "json_schema", "schema": SCHEMA}, timeout=40)
    d = json.loads(r.text)
    return bool(d["supported"]) and all(s["in_source"] for s in d["statements"]), r.cost_usd
