"""Pipeline versions: immutable folders pipelines/<name>/ plus the ACTIVE pointer.

A version holds its config, prompt, chunks, embeddings and a manifest of file hashes and
pinned model revisions. `pipelines/ACTIVE` is read on every request, so switching needs no restart.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import ROOT
from .config import EMBEDDING_MODELS, RERANKER_MODEL

PIPELINES = ROOT / "pipelines"

DEFAULT_PROMPT = (ROOT / "src" / "rag" / "prompts" / "answer_v1.txt")

V1_CONFIG = dict(
    name="v1", description="Baseline: dense retrieval only, cosine cutoff, access filter only",
    embedding="bge-small", search="dense", reranker=None, metadata_boost=False, conflict_detection=False, rrf_k=60,
    candidates=30, rerank_candidates=0, top_k=5, cutoff=None, cutoffs={}, cutoff_type="cosine",
    evidence_budget=3000, top_source_reserve=0.4, effort="low", prompt="prompt.txt",
)


V2_CONFIG = dict(
    V1_CONFIG, name="v2",
    description="Hybrid (dense + BM25, RRF) -> cross-encoder -> reranker-score cutoff; conflict pull-in; metadata boost off (no measured gain)",
    search="hybrid", reranker=True, metadata_boost=False, conflict_detection=True,
    candidates=20, rerank_candidates=10, cutoff_type="reranker_logit", thinking=None, thinking_by_model={"haiku": "disabled", "sonnet": "between_tools"},
    reranker_timeout_s=2.0, daily_limit_usd=2.0,
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(vdir: Path) -> dict:
    cfg = json.loads((vdir / "config.json").read_text())
    from .embed import model_revision
    files = {p.name: sha256(p) for p in sorted(vdir.iterdir()) if p.is_file() and p.name != "manifest.json"}
    man = dict(version=cfg["name"], built_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), files=files,
               models={cfg["embedding"]: dict(repo=EMBEDDING_MODELS[cfg["embedding"]],
                                              revision=model_revision(EMBEDDING_MODELS[cfg["embedding"]])),
                       **({"reranker": dict(repo=RERANKER_MODEL, revision=model_revision(RERANKER_MODEL))} if cfg.get("reranker") else {})})
    (vdir / "manifest.json").write_text(json.dumps(man, indent=1))
    return man


def verify_manifest(vdir: Path) -> list[str]:
    """Return a list of problems (empty = intact)."""
    man = json.loads((vdir / "manifest.json").read_text())
    return [f"{n}: hash mismatch" for n, h in man["files"].items() if not (vdir / n).exists() or sha256(vdir / n) != h]


def build_version(config: dict, prompt_file: Path = DEFAULT_PROMPT) -> Path:
    from .chunk import chunk_corpus
    from .embed import embed_passages
    from .ingest import load_documents
    vdir = PIPELINES / config["name"]
    vdir.mkdir(parents=True, exist_ok=True)
    chunks = chunk_corpus(load_documents())
    (vdir / "chunks.jsonl").write_text("\n".join(json.dumps(c.to_dict()) for c in chunks) + "\n")
    np.save(vdir / "embeddings.npy", embed_passages(config["embedding"], [c.text for c in chunks]))
    (vdir / "prompt.txt").write_text(prompt_file.read_text())
    (vdir / "config.json").write_text(json.dumps(config, indent=1))
    write_manifest(vdir)
    return vdir


def set_cutoff(name: str, cutoff: float, path: str | None = None):
    """`path` is the scoring path the number belongs to: reranker | hybrid | bm25 | dense.
    Each path has its own scale, so reusing one cutoff after a fallback would break abstention."""
    vdir = PIPELINES / name
    cfg = json.loads((vdir / "config.json").read_text())
    path = path or ("dense" if cfg["search"] == "dense" else "reranker")
    cfg.setdefault("cutoffs", {})[path] = round(float(cutoff), 4)
    if path in ("dense", "reranker"):
        cfg["cutoff"] = round(float(cutoff), 4)
    (vdir / "config.json").write_text(json.dumps(cfg, indent=1))
    write_manifest(vdir)


def active_version() -> str:
    return (PIPELINES / "ACTIVE").read_text().strip()


def set_active(name: str):
    if not (PIPELINES / name / "manifest.json").exists():
        raise FileNotFoundError(name)
    (PIPELINES / "ACTIVE").write_text(name + "\n")
