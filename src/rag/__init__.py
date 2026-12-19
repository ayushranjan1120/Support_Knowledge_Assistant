"""Support Knowledge Assistant: retrieval-augmented answers with citations."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Keep downloaded models inside the project folder (gitignored) so the demo
# does not depend on the network for retrieval.
os.environ.setdefault("HF_HOME", str(ROOT / "models_cache"))
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
