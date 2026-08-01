from __future__ import annotations

import time
from typing import Any, List, Sequence

from ..base import (
    AIConfig,
    AIProviderError,
    AIResponse,
    BaseAIProvider,
    Prompt,
)

class RouterProvider(BaseAIProvider):
    """
    Unified LLM Router Provider yang mengelola failover dan optimasi biaya.
    Mengurutkan provider dari yang paling murah ke yang paling mahal (atau prioritas),
    serta mendeteksi provider yang tidak sehat (Circuit Breaker).
    """

    def __init__(
        self,
        providers: List[BaseAIProvider],
        config: AIConfig | None = None,
        cool_down_seconds: int = 60,
    ) -> None:
        super().__init__(config)
        self.providers = providers
        self.cool_down_seconds = cool_down_seconds

    @property
    def name(self) -> str:
        return "router"

    @property
    def version(self) -> str:
        return "1.0.0"

    def is_available(self) -> bool:
        # Tersedia jika ada minimal satu provider di bawahnya yang aktif/available
        return any(p.is_available() for p in self.providers)

    def _get_sorted_healthy_providers(self) -> List[BaseAIProvider]:
        """
        Menyaring provider yang sehat (dan tersedia), lalu mengurutkannya
        berdasarkan biaya terkecil (cost_per_1k_tokens) ke terbesar.
        """
        healthy_providers = []
        for provider in self.providers:
            # Panggil check_health() untuk reset cooldown jika waktu cooldown sudah lewat
            if provider.check_health() and provider.is_available():
                healthy_providers.append(provider)
        
        # Urutkan berdasarkan cost_per_1k_tokens secara menaik (murah ke mahal)
        healthy_providers.sort(key=lambda p: p.cost_per_1k_tokens)
        return healthy_providers

    def generate_text(self, prompt: Prompt, **kwargs: Any) -> AIResponse:
        """
        Mengirimkan request generate teks ke provider termurah yang sehat.
        Jika provider tersebut gagal atau terkena rate limit,
        sistem menandainya tidak sehat dan melakukan failover ke provider berikutnya.
        """
        start_time = time.perf_counter()
        
        # Dapatkan list provider sehat dan termurah
        candidates = self._get_sorted_healthy_providers()
        if not candidates:
            raise AIProviderError("Semua AI provider tidak tersedia atau tidak sehat.", provider=self.name)

        last_error = None
        for provider in candidates:
            try:
                self.logger.info("Routing request ke provider: %s (cost: %s)", provider.name, provider.cost_per_1k_tokens)
                
                # Menurunkan config atau kwargs tambahan ke provider
                # Jika provider memiliki mekanisme internal retry sendiri, kita bisa andalkan atau sesuaikan config-nya
                response = provider.generate_text(prompt, **kwargs)
                return response
            except Exception as exc:
                self.logger.warning(
                    "Provider '%s' gagal memproses request. Error: %s. Melakukan mark unhealthy.",
                    provider.name,
                    str(exc)
                )
                # Tandai provider tidak sehat (Circuit Breaker terpicu)
                provider.mark_unhealthy(cool_down_seconds=self.cool_down_seconds)
                last_error = exc
                continue

        # Jika sampai di sini berarti semua provider kandidat gagal
        raise AIProviderError(
            f"Seluruh provider gagal memproses request. Error terakhir: {str(last_error)}",
            provider=self.name,
            cause=last_error
        )

__all__ = ("RouterProvider",)