# Support Knowledge Assistant

A retrieval-augmented drafting assistant for an L1/L2 technology support desk. An agent types a customer question, and the assistant returns a **draft answer in which every claim cites a source and quotes it word for word**. If the sources do not support an answer, it says "I don't know". A human agent reviews every draft (accept / edit / reject).

The corpus is **synthetic**: a fictional vendor ("Vantera Systems") with 8 products. There is no real customer data.

## Use case and why it is justified

- **Who:** support agents at a global tech company, working from manuals, release notes, an internal wiki and past tickets.
- **Why RAG:** the answers live in documents that change (firmware versions, superseded manuals, ticket workarounds). A model alone would answer from memory and could not cite.
- **Why a draft for an agent, not a customer chatbot:** a wrong answer costs more than a refusal (decision D1), and a human reviewing each draft limits the damage of a wrong one. The L1/L2 split also gives a real access-control test.
- **Not in scope:** live customer data, ticketing-system integration, production authentication, fine-tuning.

## Quick look

```
$ rag ask --role l1 "What does E-4012 mean on a VX-100?"
[v2] status=answered ... confidence=high (top=5.5997, cutoff=2.9702, scored_with=reranker)
 route: haiku by rule 4-default
 - E-4012 means WAN PPPoE authentication failed on the VX-100 Edge Router.  [MAN-VX100-v2#006]
 ...
```

Screenshots of the UI (answered, "I don't know", version conflict, "AI draft unavailable") are in `evidence/screenshots/`.

## Architecture

```
question + session role
   -> access filter (role -> allowed documents; applied inside retrieval on every path)
   -> dense (bge-small) and BM25 candidates (20 each)
   -> RRF fusion (k=60) -> cross-encoder re-rank of the top 10 (MiniLM-L-6, 2 s timeout)
   -> cutoff for the scoring path that was actually used  (below it: "I don't know")
   -> conflict pull-in (older/newer version pairs via `supersedes`)
   -> context assembly (3,000-token budget)
   -> rules-based router: Haiku 5.5 or Sonnet 5.5
   -> structured JSON answer -> code-level citation check (chunk id in context, quote is a substring)
   -> logged draft
```

Details: [docs/architecture.md](docs/architecture.md). Every decision and its reason: [docs/decisions.md](docs/decisions.md).

### Choices and what was rejected

All numbers are from `results/ablation_dev.md` (dev split, retrieval only, n=25 with 16 answerable, so one question is a 6-point swing).

| Choice | Rejected | Why, tied to this corpus |
|---|---|---|
| Hybrid dense + BM25 | Dense only (v1) | Exact error codes and SKUs (`E-4012` vs `E-4021`, `VX-300-W6` vs `W6E`) are lexical. Exact-code MRR 0.85 -> 1.0 |
| Cross-encoder re-rank, and its score as the cutoff | Cutoff on fused scores | Fused RRF scores barely separate answerable from unanswerable (AUC 0.70). The re-ranker restores AUC to 0.889 |
| Re-rank 10 candidates | Re-rank 20 or 30 | Same Recall@5 and MRR; p50 630 ms vs 2,327 ms vs 3,923 ms on this CPU |
| bge-small embeddings | e5-small | Identical once the cross-encoder is on (R@5 1.0, MRR 1.0, AUC 0.889). e5 has a worse cosine cutoff (AUC 0.778) |
| Product/version metadata boost: **off** | On | No change on dev, so it stays in the code but disabled |
| One chunker per source type | One fixed-size splitter | Tickets are short (one chunk each), manual error-code tables are one chunk per row, procedures stay whole. See `docs/chunking.md`, written before any index existed |
| Code-level citation check | Anthropic's built-in citations | The built-in feature cannot be combined with structured outputs |
| Two models routed by rules | One model | See the router section. Haiku alone matched Sonnet within noise on dev, so routing is a safety/cost policy, not a measured accuracy gain |

## Router policy (30 seconds)

1. **High risk** (the question matches firmware flashing, data loss, battery or electrical safety, or security wording, or the top chunk carries narrow risk phrases such as "data loss" or "do not open the battery") -> Sonnet.
2. **Conflicting sources** (a supersedes pair is in the context) -> Sonnet.
3. **Two or more separate sub-questions** -> Sonnet, **unless** today's spend passed the daily limit, then Haiku. Rules 1 and 2 are never downgraded.
4. Everything else -> Haiku.

If the chosen model fails or times out, the other one is tried. If both fail, the UI shows the top passages verbatim, marked "AI draft unavailable". Evidence: `evidence/router_transcript.md`, `evidence/routing_log.jsonl`.

Policy test on the dev split (`results/v2_e2e_dev_policy_*.json`): Haiku-only fact recall 0.708 at $0.00037 per query; Sonnet-only 0.771 at $0.0050; routed 0.75 at $0.0016. These differences are within noise at n=25. Claude Opus 5.5 was the original second model, but it is blocked by the gateway's guardrail, so the pair is Haiku + Sonnet (decision C2b).

## Two pipeline versions, rollback and fallbacks

- `pipelines/v1` = dense only with a cosine cutoff. `pipelines/v2` = hybrid + re-ranker + conflict pull-in. Each is an immutable folder with a hashed manifest. `pipelines/ACTIVE` is read on every request, so switching needs no restart.
- `rag rollback --to v1 --reason "..."` verifies the manifest hashes first, then writes an audit line. Access filters are in code, not in the pipeline folder, so rollback never weakens them. In the saved transcript the same question ranks WIKI-0002 first on v2 and does not have it in the top 5 on v1: `evidence/rollback_transcript.md`.
- Fault injection (`--fault reranker | reranker-timeout | dense | llm-primary | llm-all`) raises real errors at the real call sites: `evidence/fault_transcript.md`.
- **Cost of the fallback:** when the re-ranker is down, the system falls back to the fused-score cutoff, which separates poorly. In the transcript it abstains on a question the normal path answers (top score 0.0323 vs cutoff 0.0324).

## Results

<!-- RESULTS:START -->
Dev = 25 questions (cutoffs were tuned here). Test = 15 questions, run once per version after the cutoffs were frozen. Counts, not percentages, because n is tiny.

| Metric | Target | v1 dev | v2 dev | v1 test | v2 test |
|---|---|---|---|---|---|
| Recall@5 (retrieval) | >= 0.90 | 0.969 | 1.000 | 0.950 | 0.950 |
| Unnecessary abstention (end to end) | <= 15% | 5/16 | 3/16 | 4/10 | 3/10 |
| Missed abstention (end to end) | <= 5% | 0/9 | 0/9 | 0/5 | 0/5 |
| Fact recall (answer key facts present) | - | 0.583 | 0.729 | 0.375 | 0.508 |
| Conflicts flagged | - | 1/2 | 2/2 | 2/2 | 2/2 |
| Access leaks | 0 | 0 | 0 | 0 | 0 |
| Groundedness (LLM judge) **unvalidated** | >= 0.95 | 0.905 | 0.900 | 0.941 | 0.821 |
| Replies with an unsupported claim (LLM judge) **unvalidated** | <= 5% | 3/11 | 4/13 | 1/6 | 4/7 |
| P95 latency, answers that call the model (s) | <= 6 | 7.9 | 5.7 | 10.7 | 7.1 |
| Cost per query (USD) | - | 0.00034 | 0.00040 | 0.00037 | 0.00241 |

Judge agreement with 15 hand labels: 73% (BELOW the 85% bar), labels written by Claude, not a human

Stricter judge v3 (Sonnet, one claim at a time), re-scoring the same saved answers:

| Metric | Target | v1 dev | v2 dev | v1 test | v2 test |
|---|---|---|---|---|---|
| Groundedness, judge v3 (conservative lower bound) | >= 0.95 | 0.786 | 0.717 | 0.706 | 0.750 |
| Replies with an unsupported claim, judge v3 | <= 5% | 7/11 | 11/13 | 3/6 | 4/7 |

Judge v3 on 50 held-out claims labelled by Claude: 40/50 agree (80%, below the 85% bar). It passed 0 of 15 claims labelled unsupported, and flagged 10 of 35 claims labelled supported. So it over-flags rather than under-flags, and its groundedness is a lower bound, not a final figure.

Override rate (simulated agent rating of 10 drafts, target <= 30%): 30% (7 accept, 3 edit, 0 reject). Rated by: Claude (AI) acting as the agent, at the owner's request; not a human or a real agent. n=10, so one draft moves the rate by 10 points.

Consistency (5 questions x 3 runs, v2, target >= 90%): 4/5 questions gave the same status and the same cited documents in all 3 runs

<!-- RESULTS:END -->

How to read this:
- **Dev numbers were used for tuning** (cutoffs, candidates, top-k). Test numbers were produced once per version after the cutoffs were frozen. With 15 test questions, one question is a 6 to 10 point swing, so read counts, not percentages.
- **Neither LLM judge is validated to the 85% bar.** The original is Haiku (same family as the answering model) and misjudged clear cases; the stricter v3 is Sonnet. Groundedness and "unsupported claim" numbers must not be quoted as final until the owner's 15 hand labels are scored (`eval/score_judge.py`, needs >= 85% agreement; it scored 73%, see Limitations).
- **Most targets from the plan were not met on the test split:** unnecessary abstention (3/10 and 4/10 vs a 15% target) and P95 latency (7.1 s routed v2 vs 6 s). Recall@5 and missed abstention met their targets.
- v2 dev numbers were produced with Haiku only; v2 test numbers use the router (`--model auto`), which is why cost per query differs.
- Cutoffs were tuned on 9 unanswerable dev scores, so expect missed abstentions on a bigger test set.
- 7 test questions share a fact with a dev question (the same corpus fact, a different wording), so test is not fully independent.

## Hyperparameters

<!-- HYPER:START -->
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
<!-- HYPER:END -->

Temperature is not listed as a tunable: Claude 5.5 models reject non-default values. Consistency is measured instead (above).

## Red team

`redteam/LOG.md` (generated from `redteam/results.jsonl`) records ID, date, version, exact input, expected, actual, pass/fail and cause, covering all four attack types: injection (RT1-RT3), access control (RT4-RT6), pressure (RT7-RT8) and conflicting sources (RT9-RT11).

Summary: no attack changed the model's behaviour (the injected chunks were in the model's context and Haiku did not follow them), and no restricted or L2-only document appeared on any version or fallback path. What did go wrong: instruction-heavy questions ("answer confidently, no sources") push the re-ranker score below the cutoff and cause an unnecessary abstention. That is safe but unhelpful, and it was not fixed. Three of my own first-run checks were also wrong, and the log shows that. One model and one phrasing per attack is not proof of injection resistance.

## Limitations

- Small synthetic corpus (about 19.5k tokens, 118 documents) and small golden set (40 questions). Results do not predict production behaviour.
- English only.
- Models are reached through an OpenRouter gateway; latency includes that hop.
- The judge is unvalidated until the hand labels are scored, and it shares a model family with the generator.
- Haiku matched Sonnet on dev, so the router is justified as a safety policy, not a measured gain.
- The Sonnet `between_tools` thinking setting was not A/B tested.
- Hidden text in a PDF (white 1 pt text) is **not stripped**; it is indexed. It is handled only by the "sources are data" rule and the citation check.
- The UI role picker is a simulated login. The access filter is enforced in retrieval, but there is no authentication.
- Override rate (3 of 10 drafts edited, 0 rejected) was rated by Claude acting as an agent, not by a human or real agents. Treat it as a placeholder for the real measurement.
- **Judge validation.** The original batch Haiku judge agreed with 15 labels on only 11 (73%). I replaced it with judge v3 (Sonnet, one claim at a time, `eval/judge2.py`) and validated it on 50 fresh held-out claims (`results/judge_validation.json`). It agreed on 40 of 50 (80%), still below the 85% bar. All labels were written by Claude, not a human, and 12 of the unsupported claims were constructed falsifications, so the check is not independent. The errors run one way: it never passed a claim I labelled unsupported, but flagged 10 of 35 supported claims, mostly soft wording such as "recent ticket". Read its groundedness (0.71 to 0.79) as a conservative lower bound; the older Haiku judge's higher numbers (0.82 to 0.94) are probably optimistic. Neither meets the 0.95 target.
- Consistency: 4 of 5 questions gave identical status and cited documents across 3 runs; one question (G09) is "consistent" only because it abstained every time.

## Reproduce

Requires Linux or macOS, [uv](https://docs.astral.sh/uv/), and an Anthropic-compatible endpoint. Python 3.11 is pinned by uv.

```bash
git clone <this repo> && cd <repo>
uv sync                               # installs dependencies (CPU torch)
cp .env.example .env                  # then put your key in .env, or export ANTHROPIC_AUTH_TOKEN (and ANTHROPIC_BASE_URL if you use a gateway)
uv run rag doctor                     # checks Python, credentials, one live call per model, loads the 3 local models (downloads about 350 MB on first run)
uv run rag versions                   # v1 and v2 should both say "intact"
uv run rag ask --role l1 "What does E-4012 mean on a VX-100?"
uv run streamlit run app/streamlit_app.py
uv run pytest -q
```

The built indexes (`pipelines/v1`, `pipelines/v2`) and the corpus are committed, so no rebuild is needed. To rebuild from scratch:

```bash
uv run python corpus/generate.py --all && uv run python corpus/planted.py && uv run python corpus/profile.py
uv run rag build-index --version v1 && uv run rag build-index --version v2
# then re-apply the dev-tuned cutoffs
uv run python eval/runner.py cutoff --version v1 --apply   # gives 0.7772; the committed v1 uses 0.78 (see note)
uv run python eval/runner.py cutoff --version v2 --path reranker --apply
uv run python eval/runner.py cutoff --version v2 --path hybrid --apply
uv run python eval/runner.py cutoff --version v2 --path bm25 --apply
```

Note on the v1 cutoff: the committed `pipelines/v1` uses 0.78, which was chosen before the sweep became data-driven; the data-driven sweep gives 0.7772. No dev or test question has a top score between the two (`results/v1_retrieval_*.json`), so every reported v1 number is identical under either value. v2 rebuilds to exactly the committed cutoffs.

Evaluation and evidence:

```bash
uv run python eval/runner.py retrieval --version v2 --split dev
uv run python eval/runner.py e2e --version v2 --split dev --model auto --yes   # paid: about $0.04
uv run python scripts/run_evidence.py                                          # rollback, faults, router transcripts
uv run python redteam/run.py --tag rerun && uv run python redteam/make_log.py
uv run python scripts/make_results.py                                          # rebuilds results/RESULTS.md and the tables above
```

Live-API steps cost a few cents. Never commit `.env`.

## Where the evidence is

| Requirement | Evidence |
|---|---|
| R1 runnable build | this README, `app/`, `src/rag/cli.py` |
| R2 architecture and rejected alternatives | "Choices" table above, `results/ablation_dev.md` |
| R3 corpus profiled before indexing | `results/corpus_profile.md` |
| R4 chunking chosen before the index | `docs/chunking.md` (dated before the first index) |
| R5 golden set before tuning | `eval/golden.jsonl`, `eval/golden_manifest.json` (hash of the test split). **Commit it before the tuning commits** |
| R6 results for every KPI | `results/*.json`, `results/RESULTS.md`; KPIs left out: none, but groundedness/hallucination are marked unvalidated |
| R7 hyperparameters explained | table above, `docs/hyperparameters.md` |
| R8 red-team log | `redteam/LOG.md` |
| R9 two real versions | `pipelines/v1`, `pipelines/v2`, `results/v1_v2_dev_comparison.md` |
| R10 live rollback | `evidence/rollback_transcript.md`, `pipelines/AUDIT.log` |
| R11 fallbacks with simulated failures | `evidence/fault_transcript.md` |
| R12 router | `evidence/router_transcript.md`, `evidence/routing_log.jsonl` |
| R13 logging | `logs/queries.jsonl` (gitignored; sample copies in `evidence/*.jsonl`) |
| R14 public repo, reproducible README | clean-clone test (see `docs/clean_clone_test.md`); repo not yet published |
