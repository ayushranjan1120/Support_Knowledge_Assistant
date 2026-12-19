# Architecture

## Components (all under `src/rag/`)

| File | Job |
|---|---|
| `ingest.py` | Reads Markdown, ticket JSONL and PDFs (pdfplumber). Hidden PDF text is kept, not stripped |
| `chunk.py` | One chunker per source type (see `docs/chunking.md`). Every chunk carries a metadata prefix (product, document, section) |
| `embed.py` | Local bge-small / e5-small with query and passage prefixes; the model revision is pinned |
| `retrieve.py` | Access filter, dense + BM25, RRF, cross-encoder re-rank with a real 2 s timeout, conflict pull-in, fault switches |
| `generate.py` | Context assembly (3,000-token budget), structured JSON output, code-level citation check |
| `router.py` | Four rules: risk, conflict, sub-questions (with a daily cost ceiling), default |
| `pipeline.py` | Ties it together: per-path cutoff, routing, fallback chain, logging |
| `versions.py` | Immutable `pipelines/vN` folders, hashed manifests, `ACTIVE` pointer, rollback checks |
| `llm.py` | The only place that calls the API; maps every failure to `LLMUnavailable`; no retries, 8 s timeout |
| `log.py` | One JSON line per query in `logs/queries.jsonl` |

## Request path

1. The session supplies the role (`public`, `l1`, `l2`). It is never read from the question text. Nobody on the desk can read `restricted` documents.
2. Retrieval filters documents by role **before** scoring, on every path (dense, BM25, hybrid, fallback).
3. The score of the top result is compared with the cutoff for the scoring path that was actually used (re-ranker logit, fused RRF, BM25, or cosine). Below it, the answer is "I don't know" and the model is not called.
4. Otherwise the router picks a model, which returns JSON: claims with `chunk_id` and a verbatim `quote`, plus any conflicts.
5. Code removes any claim whose `chunk_id` was not in the context or whose quote is not a substring of that chunk (after whitespace normalisation).
6. If the first model fails, the other is tried. If both fail, the top passages are shown verbatim, marked "AI draft unavailable".

## Why the pieces are shaped this way

- **Per-path cutoffs:** scores from different paths are on different scales, so a fallback must never reuse another path's cutoff (decision T6).
- **Versions are folders:** a rollback is a pointer change plus a hash check, and v1 stays exactly as it was built.
- **Retrieved text is data:** the system prompt says so, and the citation check enforces it structurally (an uncited claim is deleted).
- **Faults are real:** `--fault` raises the same exception types at the same call sites that a real failure would, so the fallback code that runs is the production code.

## Known weak spots

- Fused-score fallback separates answerable from unanswerable poorly (AUC 0.70).
- Instruction-like wording in a question lowers re-ranker scores and can cause an abstention.
- Hidden text in PDFs is indexed.
