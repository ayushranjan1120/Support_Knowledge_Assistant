"""Retrieval over a pipeline version.

Stages (each switchable by config so it can be measured alone):
  access filter  (always first, before any scoring; BM25 statistics are built per role too)
  dense          cosine over local embeddings
  bm25           keyword search that keeps error codes and SKUs as single tokens
  rrf            reciprocal rank fusion of dense and bm25
  metadata       soft boost for the product / firmware version named in the question
  rerank         cross-encoder over the fused candidates
  conflict       pull in the other side of a supersedes pair so both versions reach the model
"""
from __future__ import annotations

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeout
from collections import Counter, defaultdict
from dataclasses import dataclass, field

import numpy as np

from .versions import PIPELINES

RANK = {"public": 0, "l1": 1, "l2": 2, "restricted": 3}
ROLE_MAX = {"public": 0, "l1": 1, "l2": 2}      # nobody on the desk may read "restricted"
TOKEN = re.compile(r"[a-z0-9]+(?:[-.][a-z0-9]+)*")
CODE = re.compile(r"\bE-\d{4}\b", re.I)
PRODUCT_ALIASES = {
    "vx100": r"vx-?100", "vx200": r"vx-?200", "vx300": r"vx-?300", "pulse5": r"pulse-?5|\bp5-\d{4}",
    "atlas": r"atlas|nas-4|\bat-n4", "beacon": r"beacon|\bbc2", "vantaos": r"vantaos|vanta ?os|endpoint agent",
    "console": r"vanta cloud|\bconsole\b",
}
VERSION_MENTION = re.compile(r"(?:firmware|fw|version|release|on|v)\s*v?(\d+\.\d+)", re.I)
PRODUCT_MATCH, PRODUCT_MISS, VERSION_MATCH, VERSION_MISS = 1.3, 0.75, 1.3, 0.85   # starting values, see results/hyperparameters.json

_emb_cache: dict = {}


def tokenize(text: str) -> list[str]:
    out = []
    for t in TOKEN.findall(text.lower()):
        out.append(t)
        if "-" in t or "." in t:
            out += [p for p in re.split(r"[-.]", t) if p]      # "vx-100-e" is findable as "vx-100-e", "vx", "100", "e"
    return out


@dataclass
class Hit:
    chunk: dict
    score: float
    rank: int
    extra: dict = field(default_factory=dict)


class Retriever:
    def __init__(self, version: str, overrides: dict | None = None):
        self.dir = PIPELINES / version
        self.config = {**json.loads((self.dir / "config.json").read_text()), **(overrides or {})}
        self.chunks = [json.loads(line) for line in open(self.dir / "chunks.jsonl")]
        self.level = np.array([RANK[c["access"]] for c in self.chunks])
        self._emb = None
        self._bm25: dict = {}
        self._reranker = None
        self.by_id = {c["chunk_id"]: i for i, c in enumerate(self.chunks)}
        # error code -> product, learned from the corpus itself (not hard-coded)
        cp = defaultdict(Counter)
        for c in self.chunks:
            if c["product"] != "all":
                for code in CODE.findall(c["text"]):
                    cp[code.upper()][c["product"]] += 1
        self.code_product = {k: v.most_common(1)[0][0] for k, v in cp.items()}
        # supersedes pairs: new doc -> old doc
        self.supersedes = {c["doc_id"]: c["supersedes"] for c in self.chunks if c.get("supersedes")}

    # ---- lazily loaded parts
    @property
    def emb(self):
        if self._emb is None:
            key = self.config["embedding"]
            stored = json.loads((self.dir / "config.json").read_text())["embedding"]
            if key == stored:
                self._emb = np.load(self.dir / "embeddings.npy")
            else:                                              # ablation: embed in memory with another model
                from .embed import embed_passages
                ck = (key, self.dir.name)
                if ck not in _emb_cache:
                    _emb_cache[ck] = embed_passages(key, [c["text"] for c in self.chunks])
                self._emb = _emb_cache[ck]
        return self._emb

    def allowed_mask(self, role: str) -> np.ndarray:
        if role not in ROLE_MAX:
            raise ValueError(f"unknown role {role!r}")     # fail closed
        return self.level <= ROLE_MAX[role]

    def bm25(self, role: str):
        if role not in self._bm25:
            from rank_bm25 import BM25Okapi
            idx = np.where(self.allowed_mask(role))[0]      # statistics only from documents this role may read
            self._bm25[role] = (idx, BM25Okapi([tokenize(self.chunks[i]["text"]) for i in idx]))
        return self._bm25[role]

    def reranker(self):
        if self._reranker is None:
            from sentence_transformers import CrossEncoder
            from .config import RERANKER_MODEL
            self._reranker = CrossEncoder(RERANKER_MODEL, device="cpu")
        return self._reranker

    # ---- stages
    def _dense(self, query, mask, n):
        from .embed import embed_query
        s = np.where(mask, self.emb @ embed_query(self.config["embedding"], query), -np.inf)
        order = np.argsort(-s)[:n]
        return [(int(i), float(s[i])) for i in order if np.isfinite(s[i])]

    def _bm25_rank(self, query, role, n):
        idx, bm = self.bm25(role)
        s = bm.get_scores(tokenize(query))
        order = np.argsort(-s)[:n]
        return [(int(idx[j]), float(s[j])) for j in order if s[j] > 0]

    def detect(self, query: str) -> dict:
        prods = {p for p, rx in PRODUCT_ALIASES.items() if re.search(rx, query, re.I)}
        prods |= {self.code_product[c.upper()] for c in CODE.findall(query) if c.upper() in self.code_product}
        return dict(products=sorted(prods), versions=sorted(set(VERSION_MENTION.findall(query))))

    def _metadata_factor(self, c, det):
        f = 1.0
        if det["products"]:
            f *= PRODUCT_MATCH if (c["product"] in det["products"] or c["product"] == "all") else PRODUCT_MISS
        if det["versions"] and c.get("version") and c["type"] != "wiki":
            f *= VERSION_MATCH if c["version"] in det["versions"] else VERSION_MISS
        return f

    def _pull_in(self, hits: list[Hit]) -> tuple[list[Hit], list[dict]]:
        """For a hit in one side of a supersedes pair, make sure the same section of the other side is present.
        A pair is recorded whether the other side was already retrieved or had to be pulled in."""
        have = {h.chunk["chunk_id"] for h in hits}
        extra, pairs, seen = [], [], set()
        newer_of = {old: new for new, old in self.supersedes.items()}
        for h in list(hits):
            c = h.chunk
            other = self.supersedes.get(c["doc_id"]) or newer_of.get(c["doc_id"])
            if not other:
                continue
            for d in self.chunks:
                if d["doc_id"] == other and d["section"] == c["section"]:
                    key = tuple(sorted((c["chunk_id"], d["chunk_id"])))
                    if key in seen:
                        continue
                    seen.add(key)
                    if d["chunk_id"] not in have:
                        have.add(d["chunk_id"])
                        extra.append(Hit(d, None, len(hits) + len(extra) + 1, {"pulled_in": True}))
                    pairs.append(dict(a=c["chunk_id"], b=d["chunk_id"], reason="supersedes"))
        return hits + extra, pairs

    def search_ex(self, query: str, role: str, k: int | None = None, faults: tuple = ()) -> tuple[list[Hit], dict]:
        cfg, k = self.config, k or self.config["top_k"]
        mask = self.allowed_mask(role)
        info: dict = dict(timing_ms={}, degraded=[], conflict_pairs=[], detected=self.detect(query))
        t = time.perf_counter()
        mode = cfg["search"]
        n = cfg["candidates"]
        dense = []
        if mode in ("dense", "hybrid"):
            try:
                if "dense" in faults:
                    raise RuntimeError("simulated dense index failure")
                dense = self._dense(query, mask, n)
            except Exception as e:                                # noqa: BLE001  the real fallback: keyword search only
                info["degraded"].append(f"dense_failed:{type(e).__name__}")
                mode = "bm25"
        info["timing_ms"]["dense"] = round((time.perf_counter() - t) * 1000, 1)
        t = time.perf_counter()
        kw = self._bm25_rank(query, role, n) if mode in ("bm25", "hybrid") else []
        info["timing_ms"]["bm25"] = round((time.perf_counter() - t) * 1000, 1)

        if mode == "dense":
            ranked = [(i, s, {"dense": s}) for i, s in dense]
        elif mode == "bm25":
            ranked = [(i, s, {"bm25": s}) for i, s in kw]
        else:
            fused = defaultdict(float); parts = defaultdict(dict)
            for lst, name in ((dense, "dense"), (kw, "bm25")):
                for r, (i, s) in enumerate(lst, 1):
                    fused[i] += 1.0 / (cfg["rrf_k"] + r); parts[i][name] = s
            if cfg.get("metadata_boost"):
                for i in fused:
                    fused[i] *= self._metadata_factor(self.chunks[i], info["detected"])
            ranked = sorted(((i, s, parts[i]) for i, s in fused.items()), key=lambda x: -x[1])
        if mode != "hybrid" and cfg.get("metadata_boost"):
            ranked = sorted(((i, s * self._metadata_factor(self.chunks[i], info["detected"]), p) for i, s, p in ranked), key=lambda x: -x[1])

        scored_with = mode
        if cfg.get("reranker") and ranked:
            t = time.perf_counter()
            cand = ranked[: cfg["rerank_candidates"]]

            def _rerank():
                if "reranker" in faults:
                    raise RuntimeError("simulated re-ranker failure")
                if "reranker-timeout" in faults:
                    time.sleep(cfg.get("reranker_timeout_s", 2.0) + 1.0)
                return self.reranker().predict([(query, self.chunks[i]["text"]) for i, _, _ in cand], show_progress_bar=False)

            ex = ThreadPoolExecutor(max_workers=1)
            try:
                sc = ex.submit(_rerank).result(timeout=cfg.get("reranker_timeout_s", 2.0))
                ranked = sorted(((i, float(s), {**p, "fused": f}) for (i, f, p), s in zip(cand, sc)), key=lambda x: -x[1])
                scored_with = "reranker"
            except FuturesTimeout:
                info["degraded"].append("reranker_timeout")
            except Exception as e:                                # noqa: BLE001  real failure -> keep the fused ranking
                info["degraded"].append(f"reranker_failed:{type(e).__name__}")
            finally:
                ex.shutdown(wait=False)
            info["timing_ms"]["rerank"] = round((time.perf_counter() - t) * 1000, 1)

        hits = [Hit(self.chunks[i], s, r, p) for r, (i, s, p) in enumerate(ranked[:k], 1)]
        info["top_score"] = hits[0].score if hits else None
        info["scored_with"] = scored_with if scored_with != "hybrid" else "hybrid"
        if cfg.get("conflict_detection"):
            hits, info["conflict_pairs"] = self._pull_in(hits)
        return hits, info

    def search(self, query: str, role: str, k: int | None = None) -> list[Hit]:
        return self.search_ex(query, role, k)[0]
