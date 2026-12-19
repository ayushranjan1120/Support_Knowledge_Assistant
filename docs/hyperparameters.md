# Hyperparameter register

Final values after Phase 4, with the evidence. All tuning used the dev split only.

| Parameter | Start | Final | Evidence |
|---|---|---|---|
| Chunk size / overlap | manual 450/50, wiki 300/30, release note 450/50, ticket whole | 450/50, 300/30, 450/50, whole | Not tuned. Only manual config tables exceed their limit; the wiki limit and all overlaps never bind (docs/chunking.md, results/chunk_stats.json) |
| Embedding model | bge-small | bge-small-en-v1.5 | With the cross-encoder on, bge-small and e5-small are identical on dev (R@5 1.0, MRR 1.0, AUC 0.889). e5 is better only without re-ranking (1 conflict question), and its cosine scores separate abstention worse (AUC 0.778 vs 0.889) |
| Candidates per retriever | 30 | 20 | Hybrid candidate recall by N: {'5': 0.938, '10': 1.0, '20': 1.0, '30': 1.0, '50': 1.0}. It plateaus at 10; 20 keeps a margin at ~0 ms cost because dev has only 16 answerable questions |
| RRF constant k | 60 | 60 | Not changed: no dev evidence either way (common default) |
| Re-ranked candidates | 20 | 10 | Same Recall@5 and MRR at 10, 20 and 30; p50 latency 630 / 2327 / 3923 ms. 20 would use ~2.3 s of a 6 s budget |
| Chunks sent to the model (top-k) | 5 | 5 | top-k 3: recall 0.906, precision 0.854; 5: 1.0, 0.738; 8: 1.0, 0.641. 3 loses recall, 8 only dilutes precision. Groundedness/completeness at each k not run (judge unvalidated) |
| Cutoff v1 (cosine) | none | 0.78 | Dev sweep weighted 3:1 (missed vs unnecessary): 0 missed, 5 of 16 unnecessary. Tuned on 9 unanswerable scores whose max is 0.772, so expect misses on test |
| Cutoff v2 (re-ranker logit) | none | 2.9702 | Midpoint of the loss-minimising range (2.777 to 3.163): 0 missed, 3 of 16 unnecessary. Same overfit warning. Fallback-path cutoffs (fused ranking, BM25 only) are still to be set in Phase 5 |
| Evidence budget | 3000 tokens | 3000 (non-binding) | Context sent to the model: median 470, max 662 tokens. The budget never binds on this corpus, so it was not swept |
| Top-source reserve | 40% | 40% (non-binding) | Never binds for the same reason (max 662 of 3000 tokens). 0/40/60% comparison not run, and no claim is made for it |
| Effort | low | low | 5 complex dev questions: fact recall 0.73 (low) vs 0.67 (medium), slightly slower at medium. n=5, so no real difference |
| Thinking (Haiku 5.5) | adaptive default | disabled | P95 7.3 s -> 4.5 s, P50 5.1 s -> 3.1 s, fact recall 0.69 -> 0.73, identical abstention. Not available as 'disabled' on Sonnet 5.5 |
| Temperature | not settable | n/a | Claude 5.5 models reject non-default values. Consistency is measured instead (Phase 7) |
| max_tokens | 4000 | 4000 | 23 logged answer calls: all end_turn, longest output 785 tokens, 0 parse errors |
| Model timeout / retries | 8 s / 0 | 8 s / 0 | Longest answer call 3.9 s (n=23), and no model_unavailable outcomes in 110 logged queries |
| Re-ranker timeout | 2 s | 2 s | 10 candidates, warm: p50 505 ms, p95 1272 ms, max 1730 ms (n=85) |
| Product/version boost | (not in plan) | off | Multipliers 1.3 / 0.75 / 0.85 were tested: identical dev metrics to without. Kept in code behind `metadata_boost`, disabled in v2 |
