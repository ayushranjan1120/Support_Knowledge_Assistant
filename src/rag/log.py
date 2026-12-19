"""One JSON line per query: what was retrieved, how confident, which route, how long, what it cost."""
from __future__ import annotations

import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import ROOT

_lock = threading.Lock()


def log_path() -> Path:
    return Path(os.environ.get("RAG_LOG", ROOT / "logs" / "queries.jsonl"))


def new_request_id() -> str:
    return uuid.uuid4().hex[:12]


def write(record: dict) -> None:
    record = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), **record}
    p = log_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with _lock, open(p, "a") as fh:
        fh.write(json.dumps(record, default=str) + "\n")
