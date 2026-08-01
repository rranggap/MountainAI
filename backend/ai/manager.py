from __future__ import annotations

import os
from threading import Lock
from typing import Dict, Sequence, Type, TypeAlias

from ..logging_config import logger
from .base import BaseAIProvider

from .providers.gemini_provider import GeminiProvider
from .providers.huggingface_provider import HuggingFaceProvider
from .providers.ollama_provider import OllamaProvider
from .providers.openrouter_provider import OpenRouterProvider

ProviderClass: TypeAlias = Type[BaseAIProvider]

class ProviderNotFoundError(Exception):
    """Exception saat provider tidak ditemukan."""
    def __init__(self, name: str):
        super().__init__(f"Provider '{name}' tidak ditemukan.")


class AIManager:
    """
    Factory untuk membuat instance AI Provider.
    """
    _providers: dict[str, ProviderClass] = {
        "ollama": OllamaProvider,
        "gemini": GeminiProvider,
        "openrouter": OpenRouterProvider,
        "huggingface": HuggingFaceProvider,
    }
    _instances: dict[str, BaseAIProvider] = {}
    _lock = Lock()

    def register(self, name: str, provider: ProviderClass) -> None:
        """
        Mendaftarkan provider AI baru.
        """
        name = name.strip().lower()
        if not name:
            raise ValueError("Provider name tidak boleh kosong.")
        if not issubclass(provider, BaseAIProvider):
            raise TypeError("Provider harus turunan dari BaseAIProvider")

        with self._lock:
            if name in self._providers:
                logger.warning(
                    "Provider '%s' sudah terdaftar dan akan ditimpa.",
                    name,
                )

            self._providers[name] = provider
            self._instances.pop(name, None)
            logger.info("Provider '%s' registered", name)

    def unregister(self, name: str) -> None:
        """
        Menghapus provider yang terdaftar.
        """
        name = name.strip().lower()
        with self._lock:
            if name not in self._providers:
                logger.warning("Provider '%s' tidak ditemukan.", name)
                return

            self._providers.pop(name, None)
            self._instances.pop(name, None)
            logger.info("Provider '%s' removed", name)

    def clear_cache(self) -> None:
        """
        Menghapus seluruh cache instance provider.
        """
        with self._lock:
            self._instances.clear()
            logger.info("AI Provider cache cleared")

    def reset_provider(self, name: str) -> None:
        """
        Menghapus cache untuk provider spesifik.
        """
        name = name.strip().lower()
        with self._lock:
            if name in self._instances:
                self._instances.pop(name)
                logger.info("Cache for provider '%s' reset", name)

    def has_provider(self, name: str) -> bool:
        """
        Mengecek apakah provider tersedia.
        """
        return name.strip().lower() in self._providers

    def get_provider(self, name: str) -> BaseAIProvider:
        """
        Mengembalikan instance provider berdasarkan nama.

        Returns
        -------
        BaseAIProvider

        Raises
        ------
        ProviderNotFoundError
        """
        name = name.strip().lower()
        try:
            provider_cls = self._providers[name]
        except KeyError as exc:
            raise ProviderNotFoundError(name) from exc

        logger.debug("Provider '%s' selected", name)

        with self._lock:
            if name not in self._instances:
                self._instances[name] = provider_cls()
                logger.info("AI Provider '%s' initialized", name)

        return self._instances[name]

    def available(self) -> Sequence[str]:
        """
        Mengembalikan daftar provider yang tersedia.
        """
        return tuple(sorted(self._providers.keys()))

    def get_default_provider(self) -> BaseAIProvider:
        """
        Mengembalikan instance provider default dari environment variable.
        """
        provider_name = os.getenv("AI_PROVIDER", "ollama").strip().lower()
        if not self.has_provider(provider_name):
            logger.warning(
                "Provider '%s' tidak tersedia. Fallback ke ollama.",
                provider_name,
            )
            provider_name = "ollama"
        return self.get_provider(provider_name)


manager = AIManager()


__all__ = [
    "AIManager",
    "ProviderNotFoundError",
    "manager",
]
