"""Local embedding models with the query/passage prefixes each one expects."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

from . import ROOT  # noqa: F401  (sets HF_HOME before any model import)
from .config import EMBEDDING_MODELS

PREFIX = {
    "bge-small": dict(query="Represent this sentence for searching relevant passages: ", passage=""),
    "e5-small": dict(query="query: ", passage="passage: "),
}


@lru_cache(maxsize=4)
def _model(key: str):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBEDDING_MODELS[key], device="cpu")


def model_revision(repo: str) -> str:
    """Commit hash of the cached snapshot (pinned in the manifest)."""
    import os
    snap = Path(os.environ["HF_HOME"]) / "hub" / ("models--" + repo.replace("/", "--")) / "snapshots"
    return sorted(p.name for p in snap.iterdir())[-1] if snap.exists() else "unknown"


def embed_passages(key: str, texts: list[str]) -> np.ndarray:
    pre = PREFIX[key]["passage"]
    v = _model(key).encode([pre + t for t in texts], batch_size=32, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(v, dtype=np.float32)


def embed_query(key: str, text: str) -> np.ndarray:
    v = _model(key).encode([PREFIX[key]["query"] + text], normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(v[0], dtype=np.float32)
