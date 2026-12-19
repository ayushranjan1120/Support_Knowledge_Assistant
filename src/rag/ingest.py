"""Load the corpus into plain dicts: metadata from index.jsonl plus extracted text.

PDF text comes from pypdf (it also returns hidden white text, which is what
red-team item RT2 relies on). Tickets index the symptom and resolution only;
the full thread is kept in `thread` but not indexed.
"""
from __future__ import annotations

import json
from pathlib import Path

import pdfplumber
from pypdf import PdfReader

from . import ROOT

CORPUS = ROOT / "corpus" / "docs"


def _strip_front_matter(md: str) -> str:
    if md.startswith("---"):
        end = md.find("\n---", 3)
        return md[end + 4:].lstrip("\n")
    return md


def pdf_blocks(path: Path) -> list[tuple]:
    """Ordered ('text', line) and ('table', rows) blocks for a PDF.

    Tables are read as cell grids so a row keeps its header. Text outside tables
    is returned line by line. White or tiny text is NOT filtered: it is extracted
    like any other text, which is what red-team item RT2 relies on.
    """
    out: list[tuple] = []
    with pdfplumber.open(str(path)) as pdf:
        for page in pdf.pages:
            tables = page.find_tables()
            boxes = [t.bbox for t in tables]

            def outside(o, boxes=boxes):
                return not any(o["x0"] >= b[0] - 1 and o["x1"] <= b[2] + 1 and o["top"] >= b[1] - 1 and o["bottom"] <= b[3] + 1
                               for b in boxes)

            items = [(ln["top"], "text", ln["text"]) for ln in page.filter(outside).extract_text_lines()]
            for t in tables:
                rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in t.extract()]
                items.append((t.bbox[1], "table", rows))
            for _, kind, payload in sorted(items, key=lambda x: x[0]):
                out.append((kind, payload))
    return out


def load_documents(corpus: Path = CORPUS) -> list[dict]:
    index = [json.loads(line) for line in open(corpus / "index.jsonl")]
    tickets = {}
    tpath = corpus / "tickets" / "tickets.jsonl"
    if tpath.exists():
        for line in open(tpath):
            t = json.loads(line)
            tickets[t["ticket_id"]] = t
    docs = []
    for meta in index:
        d = dict(meta)
        if meta["type"] in ("manual", "release_note"):
            reader = PdfReader(str(ROOT / meta["path"]))
            d["text"] = "\n".join(p.extract_text() for p in reader.pages)
            d["blocks"] = pdf_blocks(ROOT / meta["path"])
        elif meta["type"] == "wiki":
            d["text"] = _strip_front_matter((ROOT / meta["path"]).read_text())
        elif meta["type"] == "ticket":
            t = tickets[meta["doc_id"]]
            d["text"] = f"{t['subject']}\nSymptom: {t['symptom']}\nResolution: {t['resolution_summary']}"
            d["thread"] = t["thread"]
        docs.append(d)
    return docs
