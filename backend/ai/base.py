from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import timedelta
from logging import Logger
from pathlib import Path
from typing import Any, TypeAlias

from ..logging_config import logger

Prompt: TypeAlias = str
ModelName: TypeAlias = str
ProviderName: TypeAlias = str


class AIProviderError(Exception):
    """Base exception untuk semua error AI Provider."""

    def __init__(
        self,
        message: str,
        provider: str | None = None,
        cause: Exception | None = None,
    ) -> None:
        super().__init__(message)
        self.provider = provider
        self.cause = cause

    def __str__(self) -> str:
        parts = [super().__str__()]
        if self.provider:
            parts.append(f"Provider: {self.provider}")
        if self.cause:
            parts.append(f"Cause: {str(self.cause)}")
        return " | ".join(parts)


@dataclass(
    slots=True,
    frozen=True,
)
class AIConfig:
    timeout: timedelta = timedelta(seconds=60)
    temperature: float = 0.7
    max_tokens: int = 2048
    retry: int = 3

    def __post_init__(self) -> None:
        if not (0 <= self.temperature <= 2):
            raise ValueError("Temperature harus di antara 0 dan 2.")
        if self.retry < 0:
            raise ValueError("Retry tidak boleh negatif.")
        if self.timeout.total_seconds() < 0:
            raise ValueError("Timeout tidak boleh negatif.")


@dataclass(slots=True, frozen=True)
class AIResponse:
    text: str
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency: float


@dataclass(slots=True, frozen=True)
class VideoAnalysis:
    summary: str
    objects: list[str]
    hook_score: float
    recommendation: str
    provider: str
    model: str
    latency: float


import time

class BaseAIProvider(ABC):
    """
    Base class untuk semua AI Provider.
    """

    __slots__ = (
        "logger",
        "config",
        "cost_per_1k_tokens",
        "is_healthy",
        "next_retry_time",
    )

    def __init__(
        self,
        config: AIConfig | None = None,
        cost_per_1k_tokens: float = 0.0,
    ) -> None:
        self.logger: Logger = logger
        self.config = config or AIConfig()
        self.cost_per_1k_tokens = cost_per_1k_tokens
        self.is_healthy = True
        self.next_retry_time = 0.0

    def mark_unhealthy(self, cool_down_seconds: int = 60) -> None:
        """Memicu Circuit Breaker sederhana"""
        self.is_healthy = False
        self.next_retry_time = time.time() + cool_down_seconds
        self.logger.warning("Provider '%s' ditandai TIDAK SEHAT. Cooldown %d detik.", self.name, cool_down_seconds)

    def check_health(self) -> bool:
        """Memeriksa apakah provider siap digunakan"""
        if not self.is_healthy and time.time() > self.next_retry_time:
            self.is_healthy = True  # Reset circuit breaker
            self.logger.info("Provider '%s' dipulihkan menjadi SEHAT.", self.name)
        return self.is_healthy

    @property
    @abstractmethod
    def name(self) -> str:
        """Nama provider."""
        ...

    @property
    @abstractmethod
    def version(self) -> str:
        """Versi provider atau model."""
        ...

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"timeout={self.config.timeout},"
            f"temperature={self.config.temperature})"
        )

    @property
    def supports_video(self) -> bool:
        """Apakah provider mendukung analisis video."""
        return False

    @property
    def supports_image(self) -> bool:
        """Apakah provider mendukung analisis gambar."""
        return False

    @property
    def supports_stream(self) -> bool:
        """Apakah provider mendukung streaming."""
        return False

    @abstractmethod
    def is_available(self) -> bool:
        """Cek apakah provider siap digunakan."""
        ...

    @abstractmethod
    def generate_text(self, prompt: Prompt, **kwargs: Any) -> AIResponse:
        """
        Menghasilkan respons teks dari model AI.

        Parameters
        ----------
        prompt : Prompt
            Input teks untuk model.
        **kwargs : Any
            Argumen tambahan untuk provider.

        Returns
        -------
        AIResponse
            Respons teks beserta metadata dari model.

        Raises
        ------
        AIProviderError
            Jika terjadi kesalahan saat generate.
        """
        ...


class VideoAIProvider(BaseAIProvider):
    """
    Interface untuk provider yang mendukung analisis video.
    """

    @property
    def supports_video(self) -> bool:
        """Apakah provider mendukung analisis video."""
        return True

    @abstractmethod
    def analyze_video(
        self,
        video_path: Path | str,
        prompt: Prompt,
        **kwargs: Any,
    ) -> VideoAnalysis:
        """
        Analisis video menggunakan AI.

        Parameters
        ----------
        video_path : Path | str
            Path ke file video.
        prompt : Prompt
            Instruksi analisis.
        **kwargs : Any
            Argumen tambahan untuk provider.

        Returns
        -------
        VideoAnalysis
            Hasil analisis video terstruktur.

        Raises
        ------
        AIProviderError
            Jika terjadi kesalahan saat analisis.
        """
        ...


__all__ = (
    "AIConfig",
    "AIProviderError",
    "AIResponse",
    "BaseAIProvider",
    "VideoAIProvider",
    "VideoAnalysis",
)
