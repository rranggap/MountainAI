from __future__ import annotations

import os
import time
from typing import Any

import requests
from ..base import AIConfig, AIProviderError, AIResponse, BaseAIProvider, Prompt

class OllamaProvider(BaseAIProvider):
    """
    Provider untuk Ollama local LLM.
    """

    _API_GENERATE = "/generate"
    _API_TAGS = "/tags"

    def __init__(
        self,
        config: AIConfig | None = None,
        model: str | None = None,
        cost_per_1k_tokens: float = 0.0,  # Ollama gratis/lokal
    ) -> None:
        super().__init__(config, cost_per_1k_tokens=cost_per_1k_tokens)
        self._model = (
            model
            or os.getenv("OLLAMA_MODEL")
            or "qwen3:8b"
        )
        self._base_url = os.getenv("OLLAMA_URL", "http://localhost:11434/api")
        self._session = requests.Session()

    @property
    def name(self) -> str:
        return "ollama"

    @property
    def version(self) -> str:
        return self._model

    def is_available(self) -> bool:
        try:
            response = self._session.get(f"{self._base_url}{self._API_TAGS}", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def generate_text(self, prompt: Prompt, **kwargs: Any) -> AIResponse:
        """
        Generate teks menggunakan model Ollama dengan mekanisme retry.

        Args:
            prompt: Prompt yang akan dikirim ke model.
            **kwargs: Argumen tambahan.

        Returns:
            AIResponse: Objek respons berisi teks dan metadata token.

        Raises:
            AIProviderError: Jika gagal setelah semua percobaan retry.
        """
        start_time = time.perf_counter()
        payload: dict[str, Any] = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.config.temperature,
                "num_predict": self.config.max_tokens,
            },
        }

        last_exc = None
        for attempt in range(self.config.retry + 1):
            try:
                response = self._session.post(
                    f"{self._base_url}{self._API_GENERATE}",
                    json=payload,
                    timeout=float(self.config.timeout.total_seconds()),
                )
                response.raise_for_status()
                data = response.json()

                if "response" not in data:
                    raise AIProviderError("Invalid Ollama response", provider=self.name)

                latency = time.perf_counter() - start_time
                prompt_tokens = data.get("prompt_eval_count") or 0
                completion_tokens = data.get("eval_count") or 0

                return AIResponse(
                    text=data.get("response", ""),
                    provider=self.name,
                    model=self._model,
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    total_tokens=prompt_tokens + completion_tokens,
                    latency=latency,
                )
            except requests.RequestException as exc:
                last_exc = exc
                self.logger.warning(
                    "Attempt %d failed: %s", attempt + 1, str(exc)
                )
                if attempt < self.config.retry:
                    time.sleep(1)
                    continue

        self.logger.exception("Failed generating text using Ollama after retries")
        raise AIProviderError(
            f"Gagal generate teks setelah {self.config.retry + 1} percobaan: {str(last_exc)}",
            provider=self.name,
            cause=last_exc,
        )

__all__ = ("OllamaProvider",)