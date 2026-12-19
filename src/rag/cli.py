"""`rag` command line. Phase 0 provides `doctor`; later phases add more."""
from __future__ import annotations

import os
import sys
import time

import click

from . import ROOT
from .config import EMBEDDING_MODELS, MODELS, RERANKER_MODEL


@click.group()
def main():
    """Support Knowledge Assistant."""


def _ok(msg):
    click.echo(click.style("PASS ", fg="green") + msg)


def _fail(msg):
    click.echo(click.style("FAIL ", fg="red") + msg)


@main.command()
@click.option("--skip-models", is_flag=True, help="Skip local model downloads.")
@click.option("--skip-api", is_flag=True, help="Skip live API calls.")
def doctor(skip_models, skip_api):
    """Check environment, credentials, live model calls and local models."""
    failures = 0

    # 1. Python
    v = sys.version_info
    if (v.major, v.minor) == (3, 11):
        _ok(f"Python {v.major}.{v.minor}.{v.micro}")
    else:
        _fail(f"Python {v.major}.{v.minor} (expected 3.11 pinned by uv)")
        failures += 1

    # 2. Secrets hygiene: names only, never values
    if (ROOT / ".env").exists():
        click.echo("note  .env exists; confirm it is gitignored (it is listed in .gitignore)")
    have_token = bool(os.environ.get("ANTHROPIC_AUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY"))
    (_ok if have_token else _fail)("API credential present in environment" if have_token
                                   else "no ANTHROPIC_AUTH_TOKEN or ANTHROPIC_API_KEY in environment")
    failures += 0 if have_token else 1
    click.echo(f"note  ANTHROPIC_BASE_URL {'is set' if os.environ.get('ANTHROPIC_BASE_URL') else 'is not set (default endpoint)'}")

    # 3. Live call to each router model
    if not skip_api and have_token:
        from .llm import LLMUnavailable, call
        for key, m in MODELS.items():
            try:
                r = call(key, "Reply with the single word: pong", "ping",
                         effort="low", max_tokens=1000, timeout=30)
                _ok(f"{key}: {m['id']} replied {r.text.strip()!r} in {r.latency_s:.2f}s, "
                    f"{r.input_tokens} in / {r.output_tokens} out tokens, ${r.cost_usd:.6f}")
                click.echo(f"      price list: ${m['price_in']}/M in, ${m['price_out']}/M out "
                           f"(cached 2026-11-03; compare with the current price page)")
            except LLMUnavailable as e:
                _fail(f"{key}: {e}")
                failures += 1
            except Exception as e:  # 4xx etc.
                _fail(f"{key}: {type(e).__name__}: {str(e)[:200]}")
                failures += 1

    # 4. Local models (downloaded once, cached in ./models_cache)
    if not skip_models:
        try:
            from sentence_transformers import CrossEncoder, SentenceTransformer
            for name, repo in EMBEDDING_MODELS.items():
                t0 = time.perf_counter()
                SentenceTransformer(repo, device="cpu")
                _ok(f"embedding {name} ({repo}) loaded in {time.perf_counter()-t0:.1f}s")
            t0 = time.perf_counter()
            CrossEncoder(RERANKER_MODEL, device="cpu")
            _ok(f"re-ranker ({RERANKER_MODEL}) loaded in {time.perf_counter()-t0:.1f}s")
        except Exception as e:
            _fail(f"local models: {type(e).__name__}: {str(e)[:300]}")
            failures += 1

    click.echo()
    if failures:
        click.echo(click.style(f"{failures} check(s) failed", fg="red"))
        sys.exit(1)
    click.echo(click.style("All checks passed", fg="green"))


@main.command("build-index")
@click.option("--version", "name", default="v1")
def build_index(name):
    """Build an immutable pipeline folder (chunks, embeddings, config, prompt, manifest)."""
    from .versions import V1_CONFIG, V2_CONFIG, build_version, set_active
    cfg = {"v1": V1_CONFIG, "v2": V2_CONFIG}.get(name)
    if cfg is None:
        raise click.UsageError("defined versions: v1, v2")
    vdir = build_version(dict(cfg))
    if not (vdir.parent / "ACTIVE").exists():
        set_active(name)
    click.echo(f"built {vdir}")


FAULTS = ["reranker", "reranker-timeout", "dense", "llm-primary", "llm-all"]


@main.command()
@click.argument("question")
@click.option("--role", default="l1", type=click.Choice(["public", "l1", "l2"]))
@click.option("--version", default=None)
@click.option("--model", "model_key", default="auto", type=click.Choice(["auto", *MODELS]))
@click.option("--fault", "faults", multiple=True, type=click.Choice(FAULTS), help="Simulate a failure at the real call site.")
def ask(question, role, version, model_key, faults):
    """Ask one question and print the cited draft."""
    from .pipeline import answer, warm_up
    warm_up(version, role)
    a = answer(question, role, version=version, model_key=model_key, faults=faults)
    click.echo(render_answer(a))


def render_answer(a: dict) -> str:
    L = [f"[{a['version']}] status={a['status']} outcome={a['outcome']} confidence={a['confidence']['label']} "
         f"(top={a['confidence']['top_score']}, cutoff={a['confidence']['cutoff']}, scored_with={a['confidence']['scored_with']}) "
         f"total={a['timing_ms']['total']}ms"]
    if a.get("route"):
        L.append(f" route: {a['route']['model']} by rule {a['route']['rule']} ({a['route']['reason']}); answered by: {a.get('model')}")
    if a["degraded"]:
        L.append(" !! DEGRADED: " + "; ".join(a["degraded"]))
    if a["draft_unavailable"]:
        L.append(" AI draft unavailable. Top passages verbatim (no generated text):")
        for p_ in a["passages"]:
            L.append(f"   [{p_['chunk_id']}] {p_['title']} / {p_['section']}\n      " + p_["text"].replace("\n", "\n      ")[:400])
    for c in a["claims"]:
        L.append(f" - {c['text']}  [{c['chunk_id']}]")
    for c in a["conflicts"]:
        L.append(f" ! CONFLICT: {c['description']}  {c['chunk_ids']}")
    if a["status"] == "unknown":
        L.append(" I don't know. Closest sources you may see:")
        for s_ in a["sources"][:3]:
            L.append(f"   {s_['chunk_id']}  {s_['title']} / {s_['section']}  ({s_['score']})")
    if a["rejected_claims"]:
        L.append(f" ({len(a['rejected_claims'])} claim(s) removed by the citation check)")
    L.append(" sources: " + ", ".join(s_["chunk_id"] for s_ in a["sources"]))
    return "\n".join(L)


@main.command()
def versions():
    """List pipeline versions, which one is active, and whether each manifest is intact."""
    from .versions import PIPELINES, active_version, verify_manifest
    act = active_version()
    for d in sorted(PIPELINES.iterdir()):
        if d.is_dir():
            bad = verify_manifest(d)
            click.echo(f"{'*' if d.name == act else ' '} {d.name}  {'intact' if not bad else 'TAMPERED: ' + ', '.join(bad)}")


@main.command()
@click.option("--to", "target", required=True)
@click.option("--reason", default="manual rollback")
def rollback(target, reason):
    """Switch the live pipeline version. Verifies file hashes first and writes an audit line."""
    import getpass
    import json
    from datetime import datetime, timezone

    from .versions import PIPELINES, active_version, set_active, verify_manifest
    vdir = PIPELINES / target
    if not (vdir / "manifest.json").exists():
        raise click.ClickException(f"no such version: {target}")
    bad = verify_manifest(vdir)
    if bad:
        raise click.ClickException(f"refusing to switch: {target} fails its manifest check: {bad}")
    frm = active_version()
    set_active(target)
    line = dict(ts=datetime.now(timezone.utc).isoformat(timespec="seconds"), who=getpass.getuser(), from_=frm, to=target, why=reason)
    with open(PIPELINES / "AUDIT.log", "a") as fh:
        fh.write(json.dumps(line) + "\n")
    click.echo(f"active: {frm} -> {target} (manifest verified; audit line written)")


@main.command("chunk-stats")
def chunk_stats():
    """Chunk the corpus and write results/chunk_stats.json."""
    import json
    import statistics as st
    from collections import defaultdict

    from .chunk import chunk_corpus
    from .ingest import load_documents
    chunks = chunk_corpus(load_documents())
    by = defaultdict(list)
    for c in chunks:
        by[c.type].append(c.tokens)
    out = {t: dict(chunks=len(v), min=min(v), median=int(st.median(v)), max=max(v)) for t, v in sorted(by.items())}
    out["total_chunks"] = len(chunks)
    out["embedding_input_limit"] = 512
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "chunk_stats.json").write_text(json.dumps(out, indent=1))
    click.echo(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
