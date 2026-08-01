import os
import time
import requests
from typing import Any
from ..base import BaseAIProvider, AIConfig, AIResponse, AIProviderError, Prompt

class HuggingFaceProvider(BaseAIProvider):
    """
    Provider untuk Hugging Face Inference API.
    """

    def __init__(
        self,
        config: AIConfig | None = None,
        cost_per_1k_tokens: float = 0.0005,  # HuggingFace Serverless API rate
    ) -> None:
        super().__init__(config, cost_per_1k_tokens=cost_per_1k_tokens)
        self._api_key = os.getenv("HUGGINGFACE_API_KEY")
        self._model_name = os.getenv("HUGGINGFACE_MODEL", "Qwen/Qwen2.5-7B-Instruct")
        self._api_url = f"https://api-inference.huggingface.co/models/{self._model_name}"
        
        self._session = requests.Session()
        self._session.headers.update({"Authorization": f"Bearer {self._api_key}"})

    @property
    def name(self) -> str:
        return "huggingface"

    @property
    def version(self) -> str:
        return self._model_name

    def is_available(self) -> bool:
        if not self._api_key:
            return False
        try:
            response = self._session.head(self._api_url, timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def close(self) -> None:
        self._session.close()

    def _prepare_payload(self, prompt: Prompt, **kwargs: Any) -> dict[str, Any]:
        parameters = {
            "max_new_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "return_full_text": False,
        }
        parameters.update(kwargs)
        return {
            "inputs": prompt,
            "parameters": parameters
        }

    def _send_request(self, payload: dict[str, Any]) -> Any:
        response = self._session.post(
            self._api_url,
            json=payload,
            timeout=self.config.timeout.total_seconds()
        )
        response.raise_for_status()
        return response.json()

    def _parse_response(self, data: Any) -> str:
        if isinstance(data, dict) and "error" in data:
            raise AIProviderError(data["error"], provider=self.name)
        
        if isinstance(data, list) and len(data) > 0:
            return data[0].get("generated_text", "")
        
        if isinstance(data, dict):
            return data.get("generated_text", "")
            
        return ""

    def generate_text(self, prompt: Prompt, **kwargs: Any) -> AIResponse:
        start_time = time.perf_counter()
        payload = self._prepare_payload(prompt, **kwargs)

        for attempt in range(self.config.retry + 1):
            try:
                data = self._send_request(payload)
                text = self._parse_response(data)
                
                latency = time.perf_counter() - start_time
                
                return AIResponse(
                    text=text,
                    provider=self.name,
                    model=self._model_name,
                    prompt_tokens=0,
                    completion_tokens=0,
                    total_tokens=0,
                    latency=latency
                )
            except requests.exceptions.RequestException as e:
                self.logger.warning(
                    "Attempt %d failed: %s",
                    attempt + 1,
                    e,
                )
                if attempt == self.config.retry:
                    raise AIProviderError(f"Gagal generate teks dari HF: {e}", provider=self.name, cause=e)
                time.sleep(1)
        
        raise AIProviderError("Gagal setelah beberapa kali percobaan", provider=self.name)