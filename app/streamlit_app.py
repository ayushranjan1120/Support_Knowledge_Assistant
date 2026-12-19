"""Support Knowledge Assistant: agent-facing draft UI.

The role picker is a SIMULATED login (there is no authentication here). The access filter
is enforced in the retrieval layer, whatever the role the UI sends.
Supports URL params ?q=...&role=l1|l2&run=1&fault=llm-all so screenshots can capture a finished answer.
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

from rag.pipeline import answer, warm_up
from rag.versions import PIPELINES, active_version

ROOT = Path(__file__).resolve().parents[1]
REVIEWS = ROOT / "logs" / "reviews.jsonl"
FAULTS = {"reranker": "Re-ranker fails", "reranker-timeout": "Re-ranker times out", "dense": "Dense index fails",
          "llm-primary": "Primary model fails", "llm-all": "All models fail"}

st.set_page_config(page_title="Support Knowledge Assistant", layout="wide")
qp = st.query_params


@st.cache_resource(show_spinner="Loading local models (first start only)...")
def _warm():
    return warm_up()


_warm()

with st.sidebar:
    st.header("Session")
    role = st.selectbox("Signed in as (simulated login)", ["l1", "l2"],
                        index=1 if qp.get("role") == "l2" else 0,
                        help="Simulated: no real authentication. Retrieval filters documents by this role.")
    act = active_version()
    versions = sorted(d.name for d in PIPELINES.iterdir() if d.is_dir())
    st.caption(f"Live pipeline: **{act}** (read on every request)")
    use = st.selectbox("Pipeline to use", versions, index=versions.index(act))
    model_key = st.selectbox("Model", ["auto", "haiku", "sonnet"], help="auto = rules-based router")
    st.divider()
    st.subheader("Fault injection (demo)")
    _pre = qp.get("fault", "").split(",")
    faults = tuple(k for k, label in FAULTS.items() if st.checkbox(label, value=k in _pre, key=f"f_{k}"))

st.title("Support Knowledge Assistant")
st.caption("Drafts for an agent to review. Every claim is cited; the assistant says it doesn't know when sources don't support an answer.")

q = st.text_area("Customer question", value=qp.get("q", ""), height=80)
go = st.button("Draft an answer", type="primary") or qp.get("run") == "1"

if go and q.strip():
    with st.spinner("Searching sources and drafting..."):
        st.session_state["res"] = answer(q.strip(), role, version=use, model_key=model_key, faults=faults)
        st.session_state["res_q"], st.session_state["res_role"] = q.strip(), role

res = st.session_state.get("res")
if res:
    conf = res["confidence"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Confidence", conf["label"])
    c2.metric("Pipeline", res["version"])
    rt = res.get("route")
    c3.metric("Model", res.get("model") or "none")
    c4.metric("Time", f"{res['timing_ms']['total'] / 1000:.1f} s")
    if rt:
        st.caption(f"Route: **{rt['model']}** by rule `{rt['rule']}`: {rt['reason']}")

    for d in res["degraded"]:
        st.warning(f"Degraded mode: {d}")
    for cf in res["conflicts"]:
        st.error(f"Sources conflict: {cf['description']}  ({', '.join(cf['chunk_ids'])})")

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Draft")
        if res["draft_unavailable"]:
            st.error("AI draft unavailable. Verbatim passages from the top sources are shown below, with no generated text.")
            for p in res["passages"]:
                with st.expander(f"[{p['chunk_id']}] {p['title']} / {p['section']}", expanded=True):
                    st.text(p["text"])
        elif res["status"] == "unknown":
            st.info("I don't know. The sources don't support an answer. Closest sources are listed on the right.")
        else:
            if res["status"] == "partial":
                st.caption("Partial answer: only part of the question is supported.")
            for c in res["claims"]:
                st.markdown(f"- {c['text']}  `[{c['chunk_id']}]`")
                if c.get("quote"):
                    st.caption(f"“{c['quote']}”")
        if res["rejected_claims"]:
            st.caption(f"{len(res['rejected_claims'])} claim(s) were removed because their citation did not check out.")

        st.markdown("**Agent review**")
        b1, b2, b3 = st.columns(3)
        edit = st.text_input("Edited text (if editing)", key="edit_text")
        verdict = ("accept" if b1.button("Accept") else "edit" if b2.button("Edit") else
                   "reject" if b3.button("Reject") else None)
        if verdict:
            REVIEWS.parent.mkdir(exist_ok=True)
            with REVIEWS.open("a") as f:
                f.write(json.dumps(dict(ts=datetime.now(timezone.utc).isoformat(), request_id=res["request_id"],
                                        version=res["version"], role=st.session_state["res_role"], verdict=verdict,
                                        edited_text=edit if verdict == "edit" else None)) + "\n")
            st.success(f"Recorded: {verdict}")
    with right:
        st.subheader("Sources")
        for s in res["sources"]:
            tag = " (pulled in for conflict check)" if s.get("pulled_in") else ""
            st.markdown(f"`{s['chunk_id']}` {s['title']} / {s['section']}  \nscore {s['score']}{tag}")
        st.caption(f"scored with {conf['scored_with']}; top {conf['top_score']}, cutoff {conf['cutoff']}")
