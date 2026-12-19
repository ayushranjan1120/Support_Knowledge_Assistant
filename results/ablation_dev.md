# Ablation (dev split, retrieval only)

Each row adds or swaps one thing. n=25 dev questions (16 answerable), so differences of one question are noise.

| Config | Recall@5 | Recall@ctx | Precision@5 | MRR | exact-code MRR | AUC answerable vs not | best cutoff: missed / unnecessary | p50 ms |
|---|---|---|---|---|---|---|---|---|
| A0 dense bge-small (= v1) | 0.969 | 0.969 | 0.662 | 0.875 | 0.85 | 0.889 | 0 / 5 | 34.6 |
| A1 dense e5-small | 1.0 | 1.0 | 0.688 | 0.919 | 0.9 | 0.778 | 0 / 9 | 32.4 |
| A2 BM25 only | 0.906 | 0.906 | 0.713 | 0.969 | 1.0 | 0.826 | 3 / 0 | 1.0 |
| A3 hybrid bge-small (RRF) | 0.969 | 0.969 | 0.763 | 0.958 | 1.0 | 0.698 | 1 / 7 | 34.8 |
| A3e hybrid e5-small (RRF) | 1.0 | 1.0 | 0.775 | 1.0 | 1.0 | 0.653 | 1 / 12 | 37.2 |
| A4 A3 + cross-encoder | 1.0 | 1.0 | 0.738 | 1.0 | 1.0 | 0.889 | 0 / 3 | 2298.3 |
| A5 A4 + product/version boost | 1.0 | 1.0 | 0.738 | 1.0 | 1.0 | 0.889 | 0 / 3 | 2328.0 |
| A6 A5 + conflict pull-in (= v2) | 1.0 | 1.0 | 0.738 | 1.0 | 1.0 | 0.889 | 0 / 3 | 2326.6 |

Recall@ctx counts chunks pulled in by conflict handling as well as the top 5.

## Recall by source type of the expected document (top 5)

| Config | MAN | RN | WIKI | TKT |
|---|---|---|---|---|
| A0 dense bge-small (= v1) | 0.667 | 0.5 | 0.75 | 0.867 |
| A1 dense e5-small | 0.583 | 0.75 | 0.75 | 0.933 |
| A2 BM25 only | 0.333 | 0.25 | 1.0 | 1.0 |
| A3 hybrid bge-small (RRF) | 0.75 | 0.25 | 0.917 | 1.0 |
| A3e hybrid e5-small (RRF) | 0.667 | 0.75 | 0.917 | 1.0 |
| A4 A3 + cross-encoder | 0.5 | 0.75 | 1.0 | 1.0 |
| A5 A4 + product/version boost | 0.5 | 0.75 | 1.0 | 1.0 |
| A6 A5 + conflict pull-in (= v2) | 0.5 | 0.75 | 1.0 | 1.0 |

## Sweeps

- Recall of the hybrid candidate set by N: {5: 0.938, 10: 1.0, 20: 1.0, 30: 1.0, 50: 1.0}
- Re-ranker candidates: {10: {'recall5': 1.0, 'mrr': 1.0, 'p50_ms': 629.8, 'p95_ms': 1299.4}, 20: {'recall5': 1.0, 'mrr': 1.0, 'p50_ms': 2327.2, 'p95_ms': 2912.1}, 30: {'recall5': 1.0, 'mrr': 1.0, 'p50_ms': 3923.0, 'p95_ms': 4471.1}}
- top_k: {3: {'recall5': 0.906, 'precision': 0.854}, 5: {'recall5': 1.0, 'precision': 0.738}, 8: {'recall5': 1.0, 'precision': 0.641}}
