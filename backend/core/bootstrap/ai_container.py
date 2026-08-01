from backend.ai.providers.gemini_provider import GeminiProvider
from backend.ai.providers.openrouter_provider import OpenRouterProvider
from backend.ai.providers.ollama_provider import OllamaProvider
from backend.ai.providers.router import UnifiedLLMRouter
from backend.ai.providers.base_provider import BaseAIProviderAdapter # Import the adapter

def bootstrap_ai_router() -> UnifiedLLMRouter:
    # Inisialisasi provider dengan estimasi harga
    # Wrap existing BaseAIProvider instances with BaseAIProviderAdapter
    ollama_adapter = BaseAIProviderAdapter(OllamaProvider(name="Ollama-Local", cost_per_1k_tokens=0.0))
    gemini_adapter = BaseAIProviderAdapter(GeminiProvider(name="Gemini-Flash", cost_per_1k_tokens=0.0001))
    openrouter_adapter = BaseAIProviderAdapter(OpenRouterProvider(name="OpenRouter-GPT4", cost_per_1k_tokens=0.01))
    
    # Registrasi ke Router (Ollama akan selalu diprioritaskan karena gratis)
    router = UnifiedLLMRouter(providers=[ollama_adapter, gemini_adapter, openrouter_adapter])
    return router