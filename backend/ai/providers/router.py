import asyncio
import logging
from typing import List
from .base_provider import BaseProvider

class AIProviderError(Exception): pass
class RateLimitError(AIProviderError): pass

class UnifiedLLMRouter:
    def __init__(self, providers: List[BaseProvider]):
        # Strategy: Automatic Cost Optimization
        # Mengurutkan provider dari yang termurah ke yang termahal
        self.providers = sorted(providers, key=lambda p: p.cost_per_1k_tokens)
        self.logger = logging.getLogger("MountainAI.LLMRouter")

    async def generate(self, prompt: str, max_retries: int = 3) -> str:
        last_exception = None
        
        for provider in self.providers:
            # 1. Automatic Health Check & Circuit Breaker
            if not provider.check_health():
                self.logger.warning(f"⏩ Provider {provider.name} sedang tidak sehat. Fallback ke provider berikutnya.")
                continue
                
            # 2. Execution with Automatic Retry
            for attempt in range(max_retries):
                try:
                    self.logger.info(f"🔄 Mencoba generasi dengan {provider.name} (Percobaan {attempt+1})")
                    response = await provider.generate_text(prompt)
                    return response
                
                except RateLimitError as e:
                    # Automatic Rate Limit Handling: Exponential Backoff
                    wait_time = (2 ** attempt) 
                    self.logger.warning(f"⏳ Rate limit di {provider.name}. Menunggu {wait_time} detik...")
                    await asyncio.sleep(wait_time)
                    last_exception = e
                    
                except Exception as e:
                    # Jika error selain rate limit (misal: internal server error provider)
                    self.logger.error(f"❌ Provider {provider.name} gagal: {str(e)}")
                    provider.mark_unhealthy(cool_down_seconds=120)
                    last_exception = e
                    break # Langsung Fallback ke provider berikutnya
                    
        # Jika semua provider di dalam loop gagal
        self.logger.critical("🚨 SEMUA AI PROVIDER GAGAL.")
        raise RuntimeError(f"Exhausted all AI providers. Last error: {str(last_exception)}")