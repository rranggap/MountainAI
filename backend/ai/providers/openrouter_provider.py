from __future__ import annotations

import os
import time
from typing import Any

import requests
from ..base import (
    AIConfig,
    AIProviderError,
    AIResponse,
    BaseAIProvider,
    Prompt,
)

class OpenRouterProvider(BaseAIProvider):
    """
    Provider untuk OpenRouter API.
    """

    _API_CHAT = "/chat/completions"

    def __init__(
        self,
        config: AIConfig | None = None,
        model: str | None = None,
        cost_per_1k_tokens: float = 0.001,  # OpenRouter rate
    ) -> None:
        super().__init__(config, cost_per_1k_tokens=cost_per_1k_tokens)
        self._model_name = model or os.getenv("OPENROUTER_MODEL", "qwen/qwen-2.5-coder-32b-instruct:free")
        self._api_key = os.getenv("OPENROUTER_API_KEY")
        self._base_url = os.getenv("OPENROUTER_URL", "https://openrouter.ai/api/v1")
        
        if not self._api_key:
            self.logger.error("OPENROUTER_API_KEY tidak ditemukan")
            raise AIProviderError("OPENROUTER_API_KEY tidak ditemukan", provider=self.name)
        
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {self._api_key}",
            "HTTP-Referer": os.getenv("OPENROUTER_REFERER", "https://github.com/rranggap/MountainAI"),
            "X-Title": os.getenv("OPENROUTER_TITLE", "MountainAI"),
            "Content-Type": "application/json"
        })

    @property
    def name(self) -> str:
        return "openrouter"

    @property
    def version(self) -> str:
        return self._model_name

    def is_available(self) -> bool:
        return bool(self._api_key)

    def generate_text(self, prompt: Prompt, **kwargs: Any) -> AIResponse:
        """Generate teks dengan mekanisme retry dan konfigurasi dinamis."""
        start_time = time.perf_counter()
        payload = self._prepare_payload(prompt, **kwargs)

        for attempt in range(self.config.retry + 1):
            try:
                data = self._send_request(payload)
                return self._parse_response(data, start_time)
            except requests.RequestException as exc:
                self.logger.warning("Attempt %d failed: %s", attempt + 1, str(exc))
                if attempt < self.config.retry:
                    time.sleep(1)
                    continue
                self.logger.exception("OpenRouter failed after all retries")
                raise AIProviderError(f"OpenRouter error: {str(exc)}", provider=self.name, cause=exc)

    def _prepare_payload(self, prompt: Prompt, **kwargs: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self._model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": self.config.max_tokens,
        }
        payload.update(kwargs)
        return payload

    def _send_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        response = self._session.post(
            f"{self._base_url}{self._API_CHAT}",
            json=payload,
            timeout=self.config.timeout.total_seconds()
        )
        response.raise_for_status()
        return response.json()

    def _parse_response(self, data: dict[str, Any], start_time: float) -> AIResponse:
        choices = data.get("choices")
        if not choices:
            raise AIProviderError("Invalid OpenRouter response", provider=self.name)

        latency = time.perf_counter() - start_time
        usage = data.get("usage", {})

        return AIResponse(
            text=choices[0]["message"]["content"],
            provider=self.name,
            model=self._model_name,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            latency=latency,
        )

__all__ = ("OpenRouterProvider",)