from typing import Dict, Type
from backend.services.recommendation.llm_provider import LLMProvider, OllamaProvider, OpenAIProvider

class ProviderRegistry:
    _providers: Dict[str, Type[LLMProvider]] = {
        "ollama": OllamaProvider,
        "openai": OpenAIProvider,
    }

    @classmethod
    def get_provider(cls, name: str, model: str) -> LLMProvider:
        provider_class = cls._providers.get(name.lower())
        if not provider_class:
            raise ValueError(f"Provider {name} not registered")
        return provider_class(model=model)

    @classmethod
    def register(cls, name: str, provider_class: Type[LLMProvider]):
        cls._providers[name.lower()] = provider_class