from __future__ import annotations

import json
import logging
from typing import Any

from config import LLM_PROVIDER, LLM_MODEL

logger = logging.getLogger(__name__)


def call_llm(prompt: str, provider: str | None = None, model: str | None = None) -> str:
    """Configurable LLM placeholder.

    Replace this function with OpenAI, Anthropic, Gemini, local model, or an internal endpoint.
    Keep the input as a complete prompt and return a plain string. Downstream code attempts
    to parse JSON when a schema-backed response is requested.
    """
    active_provider = provider or LLM_PROVIDER
    active_model = model or LLM_MODEL
    logger.info("LLM placeholder called with provider=%s model=%s prompt_chars=%s", active_provider, active_model, len(prompt))
    return json.dumps({
        "provider": active_provider,
        "model": active_model,
        "placeholder": True,
        "message": "Replace src.llm_client.call_llm with a real model call for richer extraction and generation.",
        "prompt_preview": prompt[:1200],
    }, indent=2)


def parse_llm_json_or_fallback(response: str, fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        parsed = json.loads(response)
        return parsed if isinstance(parsed, dict) else fallback
    except Exception:
        fallback["raw_llm_response"] = response
        return fallback
