from abc import ABC, abstractmethod
import time
import asyncio
from typing import Any
from ..base import BaseAIProvider, AIProviderError as LegacyAIProviderError

class BaseProvider(ABC):
    def __init__(self, name: str, cost_per_1k_tokens: float):
        self.name = name
        self.cost_per_1k_tokens = cost_per_1k_tokens
        self.is_healthy = True
        self.next_retry_time = 0

    def mark_unhealthy(self, cool_down_seconds: int = 60):
        """Memicu Circuit Breaker sederhana"""
        self.is_healthy = False
        self.next_retry_time = time.time() + cool_down_seconds

    def check_health(self) -> bool:
        """Memeriksa apakah provider siap digunakan"""
        if not self.is_healthy and time.time() > self.next_retry_time:
            self.is_healthy = True # Reset circuit breaker
        return self.is_healthy

    @abstractmethod
    async def generate_text(self, prompt: str) -> str:
        pass


class BaseAIProviderAdapter(BaseProvider):
    """
    Adapter to wrap any BaseAIProvider (Gemini, Ollama, HuggingFace, OpenRouter)
    into the async BaseProvider interface required by UnifiedLLMRouter.
    """
    def __init__(self, provider: BaseAIProvider):
        super().__init__(name=provider.name, cost_per_1k_tokens=provider.cost_per_1k_tokens)
        self.provider = provider

    def check_health(self) -> bool:
        underlying_healthy = self.provider.check_health()
        if not underlying_healthy:
            self.is_healthy = False
            self.next_retry_time = self.provider.next_retry_time
        return super().check_health()

    def mark_unhealthy(self, cool_down_seconds: int = 60):
        super().mark_unhealthy(cool_down_seconds)
        self.provider.mark_unhealthy(cool_down_seconds)

    async def generate_text(self, prompt: str) -> str:
        loop = asyncio.get_running_loop()
        try:
            response = await loop.run_in_executor(None, self.provider.generate_text, prompt)
            return response.text
        except LegacyAIProviderError as exc:
            from .router import RateLimitError, AIProviderError
            exc_str = str(exc).lower()
            if "429" in exc_str or "rate limit" in exc_str or "ratelimit" in exc_str:
                raise RateLimitError(str(exc)) from exc
            raise AIProviderError(str(exc)) from exc
        except Exception as exc:
            from .router import RateLimitError, AIProviderError
            exc_str = str(exc).lower()
            if "429" in exc_str or "rate limit" in exc_str or "ratelimit" in exc_str:
                raise RateLimitError(str(exc)) from exc
            raise AIProviderError(str(exc)) from exc