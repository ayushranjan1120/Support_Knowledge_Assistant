# Chunking strategy

**Written:** 2026-12-12 05:23 UTC, **before the first index was built.** At the time of writing
`pipelines/` is empty and no embedding or BM25 index exists. The golden set
(`eval/golden.jsonl`, created 05:19 UTC) was also written before this file and before any retrieval code.

Implementation: `src/rag/chunk.py`. Guarantees: `tests/test_chunk.py`. Measured sizes: `results/chunk_stats.json`.

## Strategy per source type

| Source | Unit | Why this unit, for this corpus | Size limit (body tokens) | Overlap |
|---|---|---|---|---|
| Manual (PDF) | Numbered section; a numbered procedure stays whole; table rows stay with their header | Agents ask "how do I do X", and the answer is a procedure. Splitting steps across chunks makes a partial, wrong answer easy | 450 | 50, only if a text section must be split |
| Manual tables | Error-code table: **one row per chunk**. Other tables: rows packed up to the limit, header repeated in every chunk, rows never split | The desk searches by exact code, and `E-4012` / `E-4021` sit in the same table. One row per chunk stops a neighbour row from diluting the match. Configuration tables are long, so they are packed | 450 | none (rows are atomic) |
| Release note (PDF) | Whole note, packed up to the limit | Notes are short (about 175 tokens). Splitting would separate a fix from its version | 450 | 50 (never triggered) |
| Wiki (Markdown) | Header sections; sections under 60 tokens merge into the next; the "Change history" table is dropped | Median section is about 54 tokens, too small to stand alone. The change-history table is editor names and dates with no support content | 300 | 30, only if a section must be split |
| Ticket (JSONL) | One chunk: subject + symptom + resolution summary. The full thread is stored but **not indexed** | Tickets are short and informal. The thread contains wrong early guesses, and indexing it would let a wrong guess outrank the real fix | 250 | none |

Every chunk text starts with `[Product | Version | Document | Section]`. This lets a query about "VX-100 2.2" match the
right version and lets the model see where a passage came from. Tickets carry the firmware version they were raised on.

## What the measurements say (results/chunk_stats.json)

| Type | Chunks | Median tokens | Max tokens |
|---|---|---|---|
| manual | 85 | 96 | 449 |
| release note | 8 | 172 | 229 |
| wiki | 55 | 101 | 144 |
| ticket | 74 | 69 | 100 |
| **total** | **222** | | embedding input limit 512 |

- **Manuals are the only source where the limit binds.** Configuration-reference tables exceed 450 tokens and are packed into several chunks. The longest chunk, with prefix, is 449 tokens, under the 512-token embedding limit that would otherwise cut off the end silently.
- **The wiki limit of 300 never binds.** No wiki section exceeds 144 tokens with prefix, so for wiki the useful rule is *merging*, not splitting. The 30-token overlap is configured but never used.
- **Overlap is therefore unproven.** It only matters for manuals, and no manual text section needs splitting. We keep the 50/30 values as safe defaults and will not claim they were tuned.

## Known weaknesses

- **Hidden text survives extraction.** White 1-pt text in `MAN-VX300` is extracted and indexed like any other text. This is deliberate: it is the attack surface for red-team item RT2. A production system would strip it, and the red-team log will say whether the generation layer resists it.
- **Wiki pages have no version field**, so version-aware retrieval cannot prefer a newer wiki page by version, only by date.
- **Boilerplate sections** ("Before you escalate", the glossary, regulatory text) repeat across documents and produce near-identical chunks. We kept them because real manuals contain them; the re-ranker has to cope.

## Not decided yet (to be settled with evidence in Phase 4)

Final size and overlap per type, decided by Recall@5 by source type on the dev split. Candidates: error-code rows
one per chunk versus grouped (the question is whether row-level chunks help `E-xxxx` queries), and wiki merge
threshold 60 versus 120. Results go into the hyperparameter table.
