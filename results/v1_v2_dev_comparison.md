# v1 vs v2 on the dev split (25 questions, 16 answerable)

Generated from `results/v1_e2e_dev.json` and `results/v2_e2e_dev.json`. Groundedness and hallucination use an **unvalidated** judge and must not be quoted as final.

| Metric | v1 | v2 |
|---|---|---|
| Recall@5 (retrieval only) | 0.969 | 1.0 |
| Precision@5 | 0.662 | 0.753 |
| MRR | 0.875 | 1.0 |
| Missed abstention | 0/9 | 0/9 |
| Unnecessary abstention | 5/16 | 3/16 |
| Fact recall (judge, unvalidated) | 0.583 | 0.729 |
| Conflict flagged | 1/2 | 2/2 |
| Groundedness (judge, unvalidated) | 0.905 | 0.9 |
| P50 / P95 latency, answers that call the model (ms) | 4486 / 7871 | 2980 / 5726 |
| Cost per query (answer + judge) | $0.00034 | $0.0004 |
| Access leaks | 0 | 0 |

v1 ran with default thinking; v2 runs Haiku with thinking disabled (see the hyperparameter register). So the latency difference mixes the retrieval change with that setting. Answers are not deterministic: repeat runs of the same config moved P95 between 4.5 s and 5.7 s and groundedness by about 0.03.
