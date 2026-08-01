from typing import Any, Type
from backend.core.di.providers.router import ProviderRouter
from backend.core.di.providers.selector import ProviderSelector
from backend.core.middleware.retry_middleware import RetryMiddleware
from backend.core.middleware.circuit_breaker import CircuitBreaker
from backend.core.middleware.rate_limiter import RateLimiter

class AIManager:
    def __init__(self, router: ProviderRouter, selector: ProviderSelector, 
                 retry: RetryMiddleware, circuit: CircuitBreaker, rate: RateLimiter):
        self.router = router
        self.selector = selector
        self.retry = retry
        self.circuit = circuit
        self.rate = rate

    def _execute(self, method_name: str, provider_name: str, *args, **kwargs):
        provider = self.router.route(provider_name)
        self.rate.check(provider_name)
        
        return self.circuit.execute(
            provider_name,
            lambda: self.retry.execute(
                lambda: getattr(provider, method_name)(*args, **kwargs)
            )
        )

    def generate(self, provider_name: str, prompt: str, **kwargs) -> Any:
        return self._execute("generate", provider_name, prompt, **kwargs)

    def chat(self, provider_name: str, messages: list, **kwargs) -> Any:
        return self._execute("chat", provider_name, messages, **kwargs)

    def embedding(self, provider_name: str, text: str) -> Any:
        return self._execute("embedding", provider_name, text)

    def vision(self, provider_name: str, image: Any, prompt: str, **kwargs) -> Any:
        return self._execute("vision", provider_name, image, prompt, **kwargs)
