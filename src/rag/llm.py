"""Thin wrapper around the Anthropic SDK.

Credentials come from the environment only (ANTHROPIC_AUTH_TOKEN, and
ANTHROPIC_BASE_URL if set). Nothing is written to disk.
Timeouts and retries are explicit: the SDK default of 2 retries would turn
one 8 s timeout into three attempts and make the fallback fire far too late.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

import anthropic
import httpx2

from .config import MAX_TOKENS, MODEL_MAX_RETRIES, MODEL_TIMEOUT_S, MODELS


class LLMUnavailable(Exception):
    """Timeout, connection failure, server error, or a refusal."""


@dataclass
class LLMResult:
    text: str
    model: str
    stop_reason: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    cost_usd: float
    request_id: str | None


def make_client(timeout: float = MODEL_TIMEOUT_S) -> anthropic.Anthropic:
    return anthropic.Anthropic(timeout=timeout, max_retries=MODEL_MAX_RETRIES)


def cost_usd(model_key: str, in_tok: int, out_tok: int) -> float:
    m = MODELS[model_key]
    return (in_tok * m["price_in"] + out_tok * m["price_out"]) / 1_000_000


def call(
    model_key: str,
    system: str,
    user: str,
    *,
    effort: str = "low",
    max_tokens: int = MAX_TOKENS,
    timeout: float = MODEL_TIMEOUT_S,
    output_format: dict | None = None,
    thinking: dict | None = None,
    inject_fault: bool = False,
    client: anthropic.Anthropic | None = None,
) -> LLMResult:
    """One model call. No temperature: Claude 5.5 models reject non-default values."""
    client = client or make_client(timeout)
    kwargs: dict = dict(
        model=MODELS[model_key]["id"],
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
        output_config={"effort": effort, **({"format": output_format} if output_format else {})},
    )
    if thinking:
        kwargs["thinking"] = thinking
    t0 = time.perf_counter()
    try:
        if inject_fault:    # simulated outage: raised where the network call would be, so the real except-handling runs
            raise anthropic.APITimeoutError(request=httpx2.Request("POST", "https://simulated-outage.invalid/v1/messages"))
        resp = client.with_options(timeout=timeout).messages.create(**kwargs)
    except (anthropic.APITimeoutError, anthropic.APIConnectionError) as e:
        raise LLMUnavailable(f"{model_key}: network/timeout: {type(e).__name__}") from e
    except anthropic.RateLimitError as e:
        raise LLMUnavailable(f"{model_key}: rate limited") from e
    except anthropic.APIStatusError as e:
        if e.status_code >= 500:
            raise LLMUnavailable(f"{model_key}: server error {e.status_code}") from e
        raise  # 4xx is a bug in our request, not an outage: surface it
    latency = time.perf_counter() - t0

    # A refusal is a handled outcome, and the content must not be read first.
    if resp.stop_reason == "refusal":
        raise LLMUnavailable(f"{model_key}: refusal")
    text = "".join(b.text for b in resp.content if b.type == "text")
    return LLMResult(
        text=text,
        model=resp.model,
        stop_reason=resp.stop_reason,
        input_tokens=resp.usage.input_tokens,
        output_tokens=resp.usage.output_tokens,
        latency_s=latency,
        cost_usd=cost_usd(model_key, resp.usage.input_tokens, resp.usage.output_tokens),
        request_id=getattr(resp, "_request_id", None),
    )
