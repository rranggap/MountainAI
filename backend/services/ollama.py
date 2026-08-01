import logging
import os
from typing import Any

import requests

from backend.exceptions import AIError

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_GENERATE_URL: str = f"{OLLAMA_BASE_URL}/api/generate"
DEFAULT_MODEL: str = os.getenv("MODEL_NAME", "qwen3:8b")
REQUEST_TIMEOUT: int = int(os.getenv("OLLAMA_TIMEOUT", "120"))


def generate_with_ollama(prompt: str, model: str | None = None) -> str:
    """Generate text via Ollama API. Raises AIError on failure."""
    used_model = model or DEFAULT_MODEL
    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={"model": used_model, "prompt": prompt, "stream": False},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        result_data: dict[str, Any] = response.json()
        text = result_data.get("response", "").strip()
        if not text:
            raise AIError("Ollama returned empty response")
        return text
    except requests.ConnectionError as exc:
        logger.error("Cannot connect to Ollama at %s", OLLAMA_GENERATE_URL)
        raise AIError(f"Ollama connection failed: {exc}") from exc
    except requests.Timeout as exc:
        logger.error("Ollama request timed out after %ds", REQUEST_TIMEOUT)
        raise AIError(f"Ollama request timed out: {exc}") from exc
    except requests.HTTPError as exc:
        logger.error("Ollama HTTP error: %s", exc.response.status_code)
        raise AIError(f"Ollama HTTP error: {exc}") from exc
    except AIError:
        raise
    except Exception as exc:
        logger.exception("Unexpected error calling Ollama")
        raise AIError(f"Ollama error: {exc}") from exc
