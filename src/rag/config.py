"""Central constants. Prices are USD per million tokens (input, output),
from the claude-api skill, cached 2026-11-03. `rag doctor` re-prints them so
they can be compared with the current price list."""

MODELS = {
    "haiku": {"id": "claude-haiku-5-5", "price_in": 0.10, "price_out": 0.50},
    "sonnet": {"id": "claude-sonnet-5-5", "price_in": 2.00, "price_out": 10.00},
}

# Local models, all small enough for CPU. Chosen on our own golden set.
EMBEDDING_MODELS = {
    "bge-small": "BAAI/bge-small-en-v1.5",
    "e5-small": "intfloat/e5-small-v2",
}
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Section 7 starting values. Final values and evidence go in the README.
MODEL_TIMEOUT_S = 8.0
MODEL_MAX_RETRIES = 0      # the SDK default of 2 would turn one timeout into three
MAX_TOKENS = 4000          # thinking tokens count toward this
SPEND_CAP_USD = 25.0

PRODUCT_NAMES = {
    "vx100": "VX-100 Edge Router", "vx200": "VX-200 Managed Switch", "vx300": "VX-300 Wi-Fi Access Point",
    "pulse5": "Pulse-5 Smart UPS", "atlas": "Atlas NAS-4", "beacon": "Beacon C2 Camera",
    "vantaos": "VantaOS Agent", "console": "Vanta Cloud Console", "all": "All products",
}
