import logging
from backend.services.recommendation.provider_registry import ProviderRegistry
from backend.core.lifecycle.settings import settings
from backend.models.ai_insight import AIInsight

logger = logging.getLogger(__name__)

class LLMAnalyzer:
    def __init__(self):
        self.provider = ProviderRegistry.get_provider(
            settings.LLM_PROVIDER, 
            settings.LLM_MODEL
        )

    def analyze(self, prompt: str) -> AIInsight:
        logger.info("Analyzing with %s", settings.LLM_PROVIDER)
        response = self.provider.generate(prompt)
        return AIInsight(
            text=response.text,
            provider=response.provider,
            model=response.model,
            latency=response.latency,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            total_tokens=response.total_tokens,
            finish_reason=response.finish_reason,
            response_id=response.response_id
        )
