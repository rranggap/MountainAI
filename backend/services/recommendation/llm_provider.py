import requests
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from backend.core.lifecycle.settings import settings
import openai
from openai import APIConnectionError, APITimeoutError, APIStatusError

logger = logging.getLogger(__name__)

class LLMProviderError(Exception):
    pass

@dataclass(slots=True)
class LLMResponse:
    text: str
    provider: str
    model: str
    latency: float
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    finish_reason: Optional[str] = None
    response_id: Optional[str] = None

class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> LLMResponse:
        pass

class OllamaProvider(LLMProvider):
    def __init__(self, model: str):
        self.model = model
        self.url = settings.OLLAMA_URL
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "MontainAI/1.0"})

    @retry(
        stop=stop_after_attempt(3), 
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(requests.RequestException)
    )
    def generate(self, prompt: str) -> LLMResponse:
        logger.info("Calling Ollama (%s)", self.model)
        start_time = time.perf_counter()
        payload = {
            "model": self.model, 
            "prompt": prompt, 
            "stream": False,
            "options": {"temperature": settings.LLM_TEMPERATURE}
        }
        response = self.session.post(self.url, json=payload, timeout=settings.LLM_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        if "response" not in data or not data["response"].strip():
            raise LLMProviderError("Invalid or empty Ollama response")
        
        latency = time.perf_counter() - start_time
        logger.info("Ollama response received (%.2fs)", latency)
        return LLMResponse(
            text=data["response"],
            provider="ollama",
            model=self.model,
            latency=latency
        )

class OpenAIProvider(LLMProvider):
    def __init__(self, model: str):
        self.model = model
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not configured.")
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY, timeout=settings.LLM_TIMEOUT)

    @retry(
        stop=stop_after_attempt(3), 
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((APIConnectionError, APITimeoutError, APIStatusError))
    )
    def generate(self, prompt: str) -> LLMResponse:
        logger.info("Calling OpenAI (%s)", self.model)
        start_time = time.perf_counter()
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=settings.LLM_TEMPERATURE,
            max_completion_tokens=settings.LLM_MAX_TOKENS
        )
        latency = time.perf_counter() - start_time
        logger.info("OpenAI response received (%.2fs)", latency)
        usage = response.usage
        choice = response.choices[0]
        return LLMResponse(
            text=choice.message.content or "",
            provider="openai",
            model=self.model,
            latency=latency,
            prompt_tokens=usage.prompt_tokens if usage else None,
            completion_tokens=usage.completion_tokens if usage else None,
            total_tokens=usage.total_tokens if usage else None,
            finish_reason=choice.finish_reason,
            response_id=response.id
        )