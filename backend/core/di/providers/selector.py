from typing import Any, Type
from backend.core.di.providers.registry import ProviderRegistry
from backend.core.di.providers.cache import ProviderCache
from backend.core.di.providers.factory import ProviderFactory

class ProviderSelector:
    def __init__(self, registry: ProviderRegistry, cache: ProviderCache):
        self.registry = registry
        self.cache = cache

    def select(self, cls_type: Type) -> Any:
        provider = self.registry.get(cls_type)
        if not provider:
            provider = self.cache.get(cls_type)
        if not provider:
            # Use factory to create provider via DI
            provider = ProviderFactory.create(cls_type.__name__.lower(), cls_type)
            self.cache.set(cls_type, provider)
        return provider
