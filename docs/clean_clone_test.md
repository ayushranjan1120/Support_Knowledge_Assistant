# Clean-clone test (2026-12-19)

Method: copied exactly the files that git would commit (`git ls-files -co --exclude-standard`, 150 files; no `.venv`, no `models_cache`, no `.env`, no `logs/`) into an empty temp directory, then followed the README using only credentials already in the environment.

| Step | Result |
|---|---|
| `uv sync` | installed in about 17 s |
| `rag doctor` | all checks passed: credential present, live Haiku and Sonnet calls, bge-small, e5-small and the re-ranker downloaded and loaded (first run, about 10 s each) |
| `rag versions` | v1 intact, v2 intact (active) |
| `rag ask --role l1 "What does E-4012 mean on a VX-100?"` | answered, cited, confidence high, Haiku via rule 4 |
| `pytest -q` | 13 passed |
| Rebuild from scratch: `generate.py --all`, `planted.py`, `build-index` for v1 and v2, `runner.py cutoff --apply` for 4 paths, then dev retrieval | corpus rebuilt (118 documents), PLANTED.md verified, v2 cutoffs identical to the committed ones (2.9702 / 0.0324 / 16.5698), dev Recall@5 1.0, MRR 1.0. v1 cutoff rebuilds to 0.7772, not the committed 0.78 (decision T8) |

Not tested: the Streamlit UI from the clean copy (it was tested in the working copy with `streamlit.testing` and Chrome screenshots), a clone from an actual remote (no repo exists yet), and a non-Linux machine.
