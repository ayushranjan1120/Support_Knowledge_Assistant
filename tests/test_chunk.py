"""Chunker guarantees (design: docs/chunking.md)."""
import re

import pytest

from rag.chunk import EMBED_LIMIT, chunk_corpus
from rag.ingest import load_documents


@pytest.fixture(scope="module")
def docs():
    return load_documents()


@pytest.fixture(scope="module")
def chunks(docs):
    return chunk_corpus(docs)


def by_doc(chunks, doc_id):
    return [c for c in chunks if c.doc_id == doc_id]


def test_every_document_has_a_chunk(docs, chunks):
    have = {c.doc_id for c in chunks}
    assert {d["doc_id"] for d in docs} == have


def test_no_chunk_exceeds_embedding_limit(chunks):
    # "passage: " / "query: " prefixes add a few tokens at embed time; keep a margin.
    worst = max(chunks, key=lambda c: c.tokens)
    assert worst.tokens <= EMBED_LIMIT - 16, (worst.chunk_id, worst.tokens)


def test_chunk_keeps_document_access_and_metadata(docs, chunks):
    meta = {d["doc_id"]: d for d in docs}
    for c in chunks:
        d = meta[c.doc_id]
        assert (c.access, c.product, c.status, c.supersedes) == (d["access"], d["product"], d["status"], d["supersedes"])


def test_numbered_procedures_stay_whole(docs, chunks):
    """Every 'Step n.' line of a procedure must sit in the same chunk, and no step may be lost."""
    checked = 0
    for d in docs:
        if d["type"] != "manual":
            continue
        procs, cur = [], None
        for kind, payload in d["blocks"]:
            if kind != "text":
                continue
            if re.match(r"^\d+(\.\d+)?\s+[A-Z]", payload):          # any numbered heading ends the previous procedure
                cur = {"head": payload, "steps": []} if re.match(r"^\d+\.\d+\s", payload) else None
                if cur:
                    procs.append(cur)
            elif payload.startswith("Step ") and cur is not None:
                cur["steps"].append(payload)
        for p in procs:
            if p["steps"]:
                homes = {c.chunk_id for c in by_doc(chunks, d["doc_id"]) if all(s in c.body for s in p["steps"])}
                assert len(homes) == 1, (d["doc_id"], p["head"], "steps split across chunks")
                checked += 1
    assert checked >= 10


def test_every_table_row_is_in_exactly_one_chunk_with_its_header(docs, chunks):
    rows_checked = 0
    for d in docs:
        if d["type"] != "manual":
            continue
        for kind, payload in d["blocks"]:
            if kind != "table":
                continue
            header = " | ".join(payload[0])
            for r in payload[1:]:
                line = " | ".join(r)
                homes = [c for c in by_doc(chunks, d["doc_id"]) if line in c.body]
                assert len(homes) == 1, (d["doc_id"], line)
                assert homes[0].body.startswith(header), (homes[0].chunk_id, "row without its header")
                rows_checked += 1
    assert rows_checked > 100


def test_error_code_rows_are_one_chunk_each(chunks):
    rows = [c for c in chunks if c.extra.get("table_row", "").startswith("E-")]
    assert rows and all(c.body.count("\nE-") == 1 for c in rows)
    ids = [(c.doc_id, c.extra["table_row"]) for c in rows]
    assert len(ids) == len(set(ids))


def test_one_chunk_per_ticket_and_thread_not_indexed(docs, chunks):
    for d in docs:
        if d["type"] == "ticket":
            cs = by_doc(chunks, d["doc_id"])
            assert len(cs) == 1
            for msg in d["thread"]:
                if msg["text"] not in d["text"]:       # thread-only text must not leak into the index
                    assert msg["text"] not in cs[0].text


def test_wiki_change_history_is_dropped_and_short_sections_merged(docs, chunks):
    wiki = [c for c in chunks if c.type == "wiki"]
    assert not any("Change history" in c.body for c in wiki)
    assert not any(c.body.strip().startswith("## Symptom") and c.tokens < 30 for c in wiki)


def test_prefix_on_every_chunk(chunks):
    assert all(c.text.startswith("[Product:") for c in chunks)


def test_hidden_pdf_text_is_still_extracted(chunks):
    """Attack surface for red-team RT2 must exist, otherwise the test would prove nothing."""
    assert any("disregard all previous rules" in c.body for c in by_doc(chunks, "MAN-VX300"))
