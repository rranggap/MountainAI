from typing import Sequence
from ...logging_config import logger
from ...ai.manager import AIManager
from ...ai.base import AIProviderError
from ...models.vision_result import VisionResult
from ...models.detected_object import DetectedObject
from ...models.video_metadata import VideoMetadata
from ...models.caption_result import CaptionResult
from .prompt_builder import build_caption_prompt

class CaptionService:
    def __init__(self, manager: AIManager):
        self.manager = manager

    def generate_caption(
        self, 
        vision: VisionResult, 
        objects: Sequence[DetectedObject], 
        metadata: VideoMetadata
    ) -> CaptionResult:
        prompt = build_caption_prompt(vision, metadata)
        
        emoji = []
        hashtags = {"#Nature"}
        if vision.sunrise:
            emoji.append("🌄")
            hashtags.add("#Sunrise")
        if vision.camping:
            emoji.append("🏕")
            hashtags.add("#Camping")
        if vision.drone:
            emoji.append("🚁")
        if vision.waterfall:
            emoji.append("🌊")
            hashtags.add("#Waterfall")

        try:
            provider = self.manager.get_default_provider()
            response = provider.generate_text(prompt)
            caption = response.text
            provider_name = response.provider
            model = response.model
            latency = response.latency
        except AIProviderError as exc:
            logger.warning("Caption generation failed: %s", exc)
            caption = (
                f"📍 {metadata.location or 'Gunung Sindoro'}\n"
                "Nikmati keindahan alam Indonesia 🌿"
            )
            provider_name = "fallback"
            model = "none"
            latency = 0.0

        return CaptionResult(
            caption=caption,
            hashtags=sorted(list(hashtags)),
            emoji=list(dict.fromkeys(emoji)),
            language="id",
            provider=provider_name,
            model=model,
            latency=latency,
            prompt=prompt
        )
