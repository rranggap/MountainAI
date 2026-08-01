from typing import List, Any, Callable
from backend.core.di.providers.base_provider import BaseProvider

from backend.core.di.providers.load_balancer import LoadBalancer

class ProviderRouter:
    def __init__(self, providers: List[BaseProvider], load_balancer: LoadBalancer):
        self.providers = providers
        self.load_balancer = load_balancer

    def execute(self, func_name: str, *args, **kwargs) -> Any:
        # Use load balancer to pick initial provider, then fallback if needed
        provider = self.load_balancer.select(self.providers)
        try:
            func = getattr(provider, func_name)
            return func(*args, **kwargs)
        except Exception:
            # Fallback logic
            for p in self.providers:
                if p == provider: continue
                try:
                    func = getattr(p, func_name)
                    return func(*args, **kwargs)
                except Exception:
                    continue
        raise RuntimeError("All providers failed")
