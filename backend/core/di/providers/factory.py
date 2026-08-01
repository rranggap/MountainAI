from typing import Any, Type

from backend.core.di.components.resolver import DependencyResolver

class ProviderFactory:
    @staticmethod
    def create(provider_type: str, cls_type: Type, **kwargs) -> Any:
        # Resolve provider via DI container to allow injection
        provider = DependencyResolver.resolve(cls_type)
        # Apply configuration if needed
        return provider
