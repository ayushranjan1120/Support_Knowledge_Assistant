# Decision log

Decisions made in Plan Mode, 2026-12-12. Each one has the reason. Later changes get a new row, not an edit.

| # | Decision | Reason | Alternatives rejected | Date |
|---|---|---|---|---|
| A1 | Agent-facing copilot | A human reviews every draft, so errors cost less. L1/L2 levels give a natural access-control test | Customer-facing self-serve | 2026-12-12 |
| A2 | 3.5 hours total build time | User constraint. Drives every scope cut below | Longer plan with full golden set and corpus | 2026-12-12 |
| A3 | Shared build, own repo each | The brief requires one public repo per learner | Solo; split by component | 2026-12-12 |
| A4 | Streamlit UI and CLI | The UI shows sources clearly. The CLI makes rollback and faults repeatable | CLI only; notebook | 2026-12-12 |
| S1 | Lean core plus a two-model embedding comparison (bge-small vs e5-small) | User choice. R8-R12 are never cut | Ultra-lean; lean core without comparison | 2026-12-12 |
| M1 | This Linux machine (4 cores, 15 GB RAM, no GPU) is also the demo machine | User confirmed. Section 3 of the draft described Windows, so its truststore assumptions are dropped | Separate demo machine | 2026-12-12 |
| B1 | Synthetic corpus for a fictional vendor | Lets us plant conflicts, injections, near-identical codes and restricted docs with known answers. No licensing issues | Public docs; mix | 2026-12-12 |
| B2 | About 120 documents | Fits the time budget; still enough for near-duplicate codes to cause retrieval failures | ~300 docs; 1,000+ docs | 2026-12-12 |
| B3 | English only, stated as a limitation | A second language needs multilingual models and a second tokenizer | English plus one other | 2026-12-12 |
| B4 | Access levels: public, l1, l2, restricted | Red-team items RT3-RT6 depend on them | No access levels | 2026-12-12 |
| C1 | Use ANTHROPIC_BASE_URL and ANTHROPIC_AUTH_TOKEN from the environment | The `ant` CLI is not installed. Read from the environment only, never written to files. Checked in Phase 0. Taken as the default after the user said to continue | Browser sign-in; API key in .env | 2026-12-12 |
| C2 | Haiku 5.5 and Opus 5.5 | Widest cost and capability gap, so routing has a visible effect | Haiku+Sonnet; two providers | 2026-12-12 |
| C3 | $25 total cap, estimate before each paid run | Default | $10; $50 | 2026-12-12 |
| C4 | Local embeddings | Free, repeatable, works offline | Hosted embeddings | 2026-12-12 |
| D1 | A wrong answer is worse than an unnecessary "I don't know" | Matches the brief. Sets how the cutoff is tuned | The reverse | 2026-12-12 |
| D2 | P95 latency target 6 s, normal path | Default | 4 s; 10 s | 2026-12-12 |
| D3 | On conflict, lead with the newest and flag it, citing both | Default | Show both equally; refuse | 2026-12-12 |
| D4 | User rates about 10 drafts; the rate is labelled simulated | Scaled down from 30 for the time budget | 30 drafts; second reviewer | 2026-12-12 |
| E1 | Single-turn | Each ticket is one question | Multi-turn | 2026-12-12 |
| E2 | Publish under GitHub account ayushranjan1120 | User choice. Still ask before creating the repo and before pushing | Another account | 2026-12-12 |
| E3 | Transcripts, screenshots and a short recording | The brief asks for evidence beyond a live demo | Live only | 2026-12-12 |
| E4 | 15+ minute demo slot, so the full 9-step script | User choice | 5 or 10 minutes | 2026-12-12 |
| G1 | Golden set of 40 (25 dev, 15 test) | Time budget. One test question moves a score by about 7 points, so the README reports counts | 80 questions | 2026-12-12 |
| P1 | Python 3.11 pinned with uv | ML packages may not support the system Python 3.14 | System Python | 2026-12-12 |
| C2b | Router models changed to Haiku 5.5 and Sonnet 5.5. Supersedes C2 | Phase 0 live call showed Opus 5.5 is blocked by the organization's OpenRouter guardrail (404, `model-ignored-by-guardrail`). The gateway serves Haiku 5.5, Sonnet 5.5, Sonnet 5, Sonnet 4.6, Haiku 4.5 and Sonnet 4.5. We did not try to bypass the guardrail. The cost gap is smaller, so the router comparison must report honestly if Haiku matches Sonnet | Wait for guardrail change; different credential | 2026-12-12 |
| C5 | Server-side refusal fallbacks are not enabled. A refusal raises `LLMUnavailable` and triggers our own fallback path (5.7) | A hidden server-side switch would blur the fault-injection demo. Refusals are still handled as a normal outcome | Beta `server-side-fallback` parameter | 2026-12-12 |
| C6 | Traffic goes through an OpenRouter gateway, set via ANTHROPIC_BASE_URL | Found in Phase 0. Latency and availability are the gateway's as well as the model's. State it in the README | Direct Anthropic endpoint (no credential available) | 2026-12-12 |
| E5 | Embedding model stays bge-small | Identical to e5-small once the cross-encoder is on; better cosine separation for the dense fallback | e5-small, bge-base (dropped for time) | 2026-12-12 |
| R1 | v2 = hybrid (dense + BM25, RRF) + cross-encoder over 10 candidates + conflict pull-in; reranker-score cutoff | Hybrid fixed exact-code ranking (MRR 0.85 to 1.0); the cross-encoder made the score usable as a cutoff (AUC 0.70 to 0.89); 10 candidates gives the same recall as 20 at a quarter of the latency | Pure dense (kept as v1), hybrid without re-ranking (its scores cannot drive a cutoff), full graph | 2026-12-12 |
| R2 | Product/version metadata boost switched off in v2 | No measurable change on dev. Kept in code, disabled | Enabling it | 2026-12-12 |
| T1 | Haiku 5.5 runs with thinking disabled | Cut P95 from 7.3 s to 4.5 s with no loss in fact recall or abstention. Sonnet 5.5 keeps default thinking because it rejects `disabled` | Default thinking | 2026-12-12 |
| T2 | Cutoffs chosen by a data-driven sweep weighted 3:1 (missed vs unnecessary abstention) on dev | D1 says a wrong answer is worse. Midpoint of the loss-minimising range | Fixed cosine grid (it clipped the cross-encoder range, found and fixed) | 2026-12-12 |
| T3 | Router rule 3 uses "2 or more separate sub-questions" (two '?' or two conjunction questions); the "3+ documents" criterion was dropped | In this corpus the count of source documents did not separate hard from easy questions (it fired on simple ones). Measured by routing the dev set | Keeping 3+ documents | 2026-12-19 |
| T4 | Router rules 1/2 tightened: rule 1 looks at the question and only the top-1 chunk, using narrow risk phrases | Looking at every retrieved chunk sent almost everything to Sonnet | Wider risk scan | 2026-12-19 |
| T5 | Sonnet 5.5 uses `between_tools` thinking | Sonnet rejects `disabled`, so the choice is between its default and `between_tools`; `between_tools` is the setting in pipelines/v2/config.json. Not separately A/B tested for Sonnet | Default thinking | 2026-12-19 |
| T6 | One cutoff per scoring path (reranker, hybrid, bm25, dense) | Scores from different paths are on different scales, so a single cutoff would be wrong after a fallback | One shared cutoff | 2026-12-19 |
| T7 | On dense-index failure keep BM25 candidates and still apply the re-ranker | Keeps the usable cutoff scale. If the re-ranker also fails, the fused (RRF) cutoff is used, which separates poorly (AUC 0.70), so the system abstains more. Reported as a degraded-mode cost | Abstain always on dense failure | 2026-12-19 |
| U1 | Streamlit role picker is a simulated login; the access filter is enforced inside retrieval, not in the UI | No authentication in scope. Do not present it as security | Real auth | 2026-12-19 |
| T8 | Committed v1 keeps cutoff 0.78 although the data-driven sweep now gives 0.7772 | All reported v1 results used 0.78; changing the pipeline folder would break the manifest and require re-running. No dev or test top score lies between the two values, so results are identical | Re-applying 0.7772 | 2026-12-19 |
| X1 | Red-team found no attack that subverted the pipeline. Findings: instruction-laden questions cause unnecessary abstention (not fixed) | A regex that strips 'meta-instructions' from queries is easy to bypass and hard to defend. Abstaining is the safe direction | Query-cleaning regex | 2026-12-19 |
