import pytest
import asyncio
from backend.ai.providers.router import UnifiedLLMRouter, RateLimitError
from backend.ai.providers.base_provider import BaseProvider

class MockProvider(BaseProvider):
    def __init__(self, name: str, cost: float, should_fail: bool = False, is_rate_limit: bool = False):
        super().__init__(name=name, cost_per_1k_tokens=cost)
        self.should_fail = should_fail
        self.is_rate_limit = is_rate_limit
        self.calls = 0

    async def generate_text(self, prompt: str) -> str:
        self.calls += 1
        if self.is_rate_limit:
            raise RateLimitError("Rate limit hit")
        if self.should_fail:
            raise Exception("Generic failure")
        return f"Response from {self.name}"

def test_router_cost_optimization():
    async def run():
        p1 = MockProvider("expensive", 0.5)
        p2 = MockProvider("cheap", 0.1)
        router = UnifiedLLMRouter(providers=[p1, p2])
        
        response = await router.generate("hello")
        assert response == "Response from cheap"
        assert p2.calls == 1
        assert p1.calls == 0
    asyncio.run(run())

def test_router_failover():
    async def run():
        p1 = MockProvider("cheap", 0.1, should_fail=True)
        p2 = MockProvider("expensive", 0.5)
        router = UnifiedLLMRouter(providers=[p1, p2])
        
        response = await router.generate("hello")
        assert response == "Response from expensive"
        assert p1.calls == 1
        assert p2.calls == 1
        assert not p1.is_healthy
    asyncio.run(run())

def test_router_rate_limit_retry():
    async def run():
        # p1 fails with rate limit, then succeeds
        class RateLimitProvider(MockProvider):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.attempts = 0
            async def generate_text(self, prompt: str) -> str:
                self.attempts += 1
                if self.attempts == 1:
                    raise RateLimitError("Rate limit")
                return "Success"

        p1 = RateLimitProvider("cheap", 0.1)
        router = UnifiedLLMRouter(providers=[p1])
        
        response = await router.generate("hello", max_retries=2)
        assert response == "Success"
        assert p1.attempts == 2
    asyncio.run(run())
