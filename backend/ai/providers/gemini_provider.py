from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any, Union

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

from ..base import (
    AIConfig,
    AIProviderError,
    AIResponse,
    BaseAIProvider,
    Prompt,
    VideoAnalysis,
    VideoAIProvider,
)

class GeminiProvider(VideoAIProvider):
    """
    Provider untuk Google Gemini API.
    """

    _PROCESSING = "PROCESSING"

    def __init__(
        self,
        config: AIConfig | None = None,
        model: str | None = None,
        cost_per_1k_tokens: float = 0.002,  # Misal $0.002 per 1k tokens
    ) -> None:
        super().__init__(config, cost_per_1k_tokens=cost_per_1k_tokens)
        self._model_name = model or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            self.logger.error("GEMINI_API_KEY tidak ditemukan")
            raise AIProviderError("GEMINI_API_KEY tidak ditemukan", provider=self.name)
        
        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel(self._model_name)

    @property
    def name(self) -> str:
        return "gemini"

    @property
    def version(self) -> str:
        return self._model_name

    def is_available(self) -> bool:
        return bool(os.getenv("GEMINI_API_KEY"))

    def generate_text(self, prompt: Prompt, **kwargs: Any) -> AIResponse:
        """Generate teks dengan mekanisme retry dan konfigurasi dinamis."""
        start_time = time.perf_counter()
        
        config = genai.types.GenerationConfig(
            temperature=kwargs.get("temperature", self.config.temperature),
            top_p=kwargs.get("top_p"),
            top_k=kwargs.get("top_k"),
            candidate_count=kwargs.get("candidate_count"),
            max_output_tokens=self.config.max_tokens,
        )

        for attempt in range(self.config.retry + 1):
            try:
                response = self._model.generate_content(
                    prompt,
                    generation_config=config,
                )
                
                latency = time.perf_counter() - start_time
                usage = response.usage_metadata
                
                return AIResponse(
                    text=response.text,
                    provider=self.name,
                    model=self._model_name,
                    prompt_tokens=usage.prompt_token_count if usage else 0,
                    completion_tokens=usage.candidates_token_count if usage else 0,
                    total_tokens=usage.total_token_count if usage else 0,
                    latency=latency,
                )
            except Exception as exc:
                self.logger.warning("Attempt %d failed: %s", attempt + 1, str(exc))
                if attempt < self.config.retry:
                    time.sleep(1)
                    continue
                raise AIProviderError(f"Gemini error: {str(exc)}", provider=self.name, cause=exc)

    def analyze_video(self, video_path: Union[Path, str], prompt: Prompt) -> VideoAnalysis:
        """Upload dan analisis video dengan mekanisme retry dan timeout."""
        path = Path(video_path)
        if not path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        start_time = time.perf_counter()
        deadline = time.time() + self.config.timeout.total_seconds()

        for attempt in range(self.config.retry + 1):
            try:
                self.logger.info("Uploading video: %s", path.name)
                video_file = genai.upload_file(video_path)
                self.logger.info("Video uploaded: %s", video_file.name)

                while video_file.state.name == self._PROCESSING:
                    if time.time() > deadline:
                        raise AIProviderError("Video processing timeout", provider=self.name)
                    time.sleep(3)
                    video_file = genai.get_file(video_file.name)

                self.logger.info("Generating analysis for: %s", video_file.name)
                response = self._model.generate_content([video_file, prompt])
                latency = time.perf_counter() - start_time

                return VideoAnalysis(
                    summary=response.text,
                    objects=[],
                    hook_score=0,
                    recommendation="",
                    provider=self.name,
                    model=self.version,
                    latency=latency,
                )
            except Exception as exc:
                self.logger.warning("Attempt %d failed: %s", attempt + 1, str(exc))
                if attempt < self.config.retry:
                    time.sleep(1)
                    continue
                raise AIProviderError(f"Gemini video analysis error: {str(exc)}", provider=self.name, cause=exc)

__all__ = ("GeminiProvider",)