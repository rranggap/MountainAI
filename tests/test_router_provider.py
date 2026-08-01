import pytest
import time
from typing import Any
from backend.ai.base import (
    BaseAIProvider,
    AIConfig,
    AIResponse,
    AIProviderError,
    Prompt,
)
from backend.ai.providers.router_provider import RouterProvider

class MockAIProvider(BaseAIProvider):
    def __init__(self, name: str, cost: float, should_fail: bool = False, is_avail: bool = True):
        super().__init__(cost_per_1k_tokens=cost)
        self._name = name
        self.should_fail = should_fail
        self._is_avail = is_avail
        self.calls = 0

    @property
    def name(self) -> str:
        return self._name

    @property
    def version(self) -> str:
        return "1.0"

    def is_available(self) -> bool:
        return self._is_avail

    def generate_text(self, prompt: Prompt, **kwargs: Any) -> AIResponse:
        self.calls += 1
        if self.should_fail:
            raise AIProviderError(f"Mock failure from {self.name}", provider=self.name)
        return AIResponse(
            text=f"Hello from {self.name}",
            provider=self.name,
            model="mock-model",
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30,
            latency=0.01,
        )

def test_router_selects_cheapest():
    # Setup providers: Ollama (cost=0.0), Gemini (cost=0.002), OpenRouter (cost=0.001)
    ollama = MockAIProvider("ollama", 0.0)
    openrouter = MockAIProvider("openrouter", 0.001)
    gemini = MockAIProvider("gemini", 0.002)

    router = RouterProvider(providers=[gemini, ollama, openrouter])
    
    # Request generate_text
    response = router.generate_text("test prompt")
    
    assert response.text == "Hello from ollama"
    assert response.provider == "ollama"
    assert ollama.calls == 1
    assert openrouter.calls == 0
    assert gemini.calls == 0

def test_router_failover():
    # Setup providers: cheapest ollama (fails), second cheapest openrouter (succeeds)
    ollama = MockAIProvider("ollama", 0.0, should_fail=True)
    openrouter = MockAIProvider("openrouter", 0.001)
    gemini = MockAIProvider("gemini", 0.002)

    router = RouterProvider(providers=[ollama, openrouter, gemini], cool_down_seconds=5)
    
    # First call: ollama fails, failover to openrouter
    response = router.generate_text("test prompt")
    assert response.text == "Hello from openrouter"
    assert response.provider == "openrouter"
    assert ollama.calls == 1
    assert openrouter.calls == 1
    assert not ollama.is_healthy  # marked unhealthy
    
    # Second call: ollama is still cool down, so it should directly route to openrouter
    response_2 = router.generate_text("test prompt 2")
    assert response_2.text == "Hello from openrouter"
    assert response_2.provider == "openrouter"
    assert ollama.calls == 1  # Should not increase since it's unhealthy
    assert openrouter.calls == 2

def test_router_circuit_breaker_recovery():
    # Setup: ollama fails, cooldown = 1 second
    ollama = MockAIProvider("ollama", 0.0, should_fail=True)
    openrouter = MockAIProvider("openrouter", 0.001)

    router = RouterProvider(providers=[ollama, openrouter], cool_down_seconds=1)
    
    # First call triggers failure on ollama
    response = router.generate_text("test")
    assert response.provider == "openrouter"
    assert ollama.calls == 1
    assert not ollama.is_healthy
    
    # Wait for cooldown to expire
    time.sleep(1.1)
    
    # Make ollama healthy again (mock success)
    ollama.should_fail = False
    
    # Second call: ollama should recover and be called
    response_2 = router.generate_text("test 2")
    assert response_2.provider == "ollama"
    assert ollama.calls == 2
    assert ollama.is_healthy

def test_router_all_failed():
    ollama = MockAIProvider("ollama", 0.0, should_fail=True)
    openrouter = MockAIProvider("openrouter", 0.001, should_fail=True)

    router = RouterProvider(providers=[ollama, openrouter])
    
    with pytest.raises(AIProviderError) as exc_info:
        router.generate_text("test")
        
    assert "Seluruh provider gagal memproses request" in str(exc_info.value)
    assert not ollama.is_healthy
    assert not openrouter.is_healthy