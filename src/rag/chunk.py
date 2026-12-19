"""Chunkers, one per source type (design: docs/chunking.md).

* manual: split on numbered sections; a numbered procedure stays whole; every table
  row keeps its header; error-code rows are one chunk each.
* release note: the whole note is packed into as few chunks as fit.
* wiki: split on markdown headers; short sections are merged; boilerplate history dropped.
* ticket: symptom + resolution as one chunk; the thread is stored, never indexed.

Every chunk text starts with a prefix (product, version, title, section path), and no
chunk may exceed the embedding model's 512-token input limit (checked in tests).
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from functools import lru_cache

from .config import PRODUCT_NAMES

LIMITS = {"manual": 450, "release_note": 450, "wiki": 300, "ticket": 250}   # body tokens
OVERLAP = {"manual": 50, "release_note": 50, "wiki": 30, "ticket": 0}       # only when a section must be split
WIKI_MIN = 60                                                                # merge wiki sections shorter than this
EMBED_LIMIT = 512
HEADING = re.compile(r"^(\d+)(?:\.(\d+))?\s+[A-Z]")
SKIP_WIKI_SECTIONS = {"change history"}


@lru_cache(maxsize=1)
def _tok():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained("BAAI/bge-small-en-v1.5")


def count_tokens(text: str) -> int:
    return len(_tok().encode(text, add_special_tokens=False, truncation=False, verbose=False))


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    type: str
    product: str
    version: str | None
    sku: str | None
    date: str | None
    supersedes: str | None
    access: str
    status: str
    title: str
    section: str
    body: str
    text: str = ""            # prefix + body: what is embedded and shown to the model
    tokens: int = 0
    extra: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)


def _prefix(doc: dict, section: str) -> str:
    bits = [f"Product: {PRODUCT_NAMES.get(doc['product'], doc['product'])}"]
    if doc.get("version"):
        bits.append(f"Version: {doc['version']}")
    bits.append(f"Document: {doc['title']}")
    if section and section != doc["title"]:
        bits.append(f"Section: {section}")
    return "[" + " | ".join(bits) + "]"


def _make(doc, n, section, body, **extra) -> Chunk:
    pre = _prefix(doc, section)
    c = Chunk(chunk_id=f"{doc['doc_id']}#{n:03d}", doc_id=doc["doc_id"], type=doc["type"], product=doc["product"],
              version=doc.get("version"), sku=doc.get("sku"), date=doc.get("date"), supersedes=doc.get("supersedes"),
              access=doc["access"], status=doc["status"], title=doc["title"], section=section, body=body,
              text=f"{pre}\n{body}", extra=extra)
    c.tokens = count_tokens(c.text)
    return c


def _split_lines(lines: list[str], limit: int, overlap: int) -> list[list[str]]:
    """Window a list of lines to <= limit tokens, carrying ~overlap tokens into the next window."""
    out, cur, cur_t = [], [], 0
    for ln in lines:
        t = count_tokens(ln)
        if cur and cur_t + t > limit:
            out.append(cur)
            keep, kt = [], 0
            for prev in reversed(cur):
                pt = count_tokens(prev)
                if kt + pt > overlap:
                    break
                keep.insert(0, prev); kt += pt
            cur, cur_t = keep, kt
        cur.append(ln); cur_t += t
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- manual / release note
def _sections(blocks):
    """Group PDF blocks into sections keyed by numbered headings. Returns [(path, level, items)]."""
    secs, l1, cur = [], "", None
    for kind, payload in blocks:
        if kind == "text":
            m = HEADING.match(payload)
            if m:
                level = 2 if m.group(2) else 1
                if level == 1:
                    l1 = payload
                path = payload if level == 1 else f"{l1} > {payload}"
                cur = dict(path=path, level=level, items=[])
                secs.append(cur)
                continue
            if cur is None:
                continue                      # title block before the first heading
            cur["items"].append(("text", payload))
        elif cur is not None:
            cur["items"].append(("table", payload))
    return secs


def _table_chunks(doc, secs_path, rows, n0, limit):
    header, body_rows = rows[0], rows[1:]
    hdr = " | ".join(header)
    fmt = lambda r: " | ".join(r)  # noqa: E731
    out, n = [], n0
    if header and header[0] == "Code":                      # error-code table: one row per chunk
        for r in body_rows:
            out.append(_make(doc, n, secs_path, f"{hdr}\n{fmt(r)}", table_row=r[0])); n += 1
        return out
    cur, cur_t = [], count_tokens(hdr)
    for r in body_rows:
        t = count_tokens(fmt(r)) + 1
        if cur and cur_t + t > limit:
            out.append(_make(doc, n, secs_path, hdr + "\n" + "\n".join(fmt(x) for x in cur))); n += 1
            cur, cur_t = [], count_tokens(hdr)
        cur.append(r); cur_t += t
    if cur:
        out.append(_make(doc, n, secs_path, hdr + "\n" + "\n".join(fmt(x) for x in cur))); n += 1
    return out


def chunk_manual(doc) -> list[Chunk]:
    limit, ov = LIMITS["manual"], OVERLAP["manual"]
    out: list[Chunk] = []
    for sec in _sections(doc["blocks"]):
        text_lines = [p for k, p in sec["items"] if k == "text"]
        # heading line is repeated in the section path; keep the body only
        if text_lines:
            for part in _split_lines(text_lines, limit, ov):
                out.append(_make(doc, len(out), sec["path"], "\n".join(part)))
        for k, p in sec["items"]:
            if k == "table":
                out += _table_chunks(doc, sec["path"], p, len(out), limit)
    return out


def chunk_release_note(doc) -> list[Chunk]:
    limit, ov = LIMITS["release_note"], OVERLAP["release_note"]
    lines, out = [], []
    for sec in _sections(doc["blocks"]):
        lines.append(sec["path"])
        lines += [p for k, p in sec["items"] if k == "text"]
    for part in _split_lines(lines, limit, ov):
        out.append(_make(doc, len(out), doc["title"], "\n".join(part)))
    return out


# ---------------------------------------------------------------- wiki
def chunk_wiki(doc) -> list[Chunk]:
    limit, ov = LIMITS["wiki"], OVERLAP["wiki"]
    parts = [p for p in re.split(r"\n(?=#{1,3} )", doc["text"]) if p.strip()]
    secs = []
    for p in parts:
        head = p.splitlines()[0].lstrip("# ").strip()
        if head.lower() in SKIP_WIKI_SECTIONS:
            continue
        secs.append((head, p.strip()))
    out, buf, buf_head = [], [], None

    def flush():
        nonlocal buf, buf_head
        if buf:
            body = "\n\n".join(buf)
            if count_tokens(body) > limit:
                for part in _split_lines(body.splitlines(), limit, ov):
                    out.append(_make(doc, len(out), buf_head, "\n".join(part)))
            else:
                out.append(_make(doc, len(out), buf_head, body))
        buf, buf_head = [], None

    for head, text in secs:
        if buf and (count_tokens("\n\n".join(buf)) >= WIKI_MIN or count_tokens("\n\n".join(buf + [text])) > limit):
            flush()
        if not buf:
            buf_head = head
        buf.append(text)
    flush()
    return out


# ---------------------------------------------------------------- ticket
def chunk_ticket(doc) -> list[Chunk]:
    return [_make(doc, 0, "", doc["text"])]


CHUNKERS = {"manual": chunk_manual, "release_note": chunk_release_note, "wiki": chunk_wiki, "ticket": chunk_ticket}


def chunk_document(doc) -> list[Chunk]:
    return CHUNKERS[doc["type"]](doc)


def chunk_corpus(docs) -> list[Chunk]:
    return [c for d in docs for c in chunk_document(d)]
