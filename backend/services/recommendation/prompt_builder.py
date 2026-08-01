import logging
from backend.models.video_result import VideoResult
from .serializers import (
    serialize_metadata, serialize_vision, serialize_yolo, serialize_ocr, 
    serialize_whisper, serialize_rule_engine, serialize_insight, 
    serialize_scores, serialize_available_modules
)
from .prompt_template import PROMPT_TEMPLATE

logger = logging.getLogger(__name__)

def build_recommendation_prompt(result: VideoResult) -> str:
    prompt = PROMPT_TEMPLATE.format(
        metadata=serialize_metadata(result.metadata),
        vision=serialize_vision(result.vision),
        yolo=serialize_yolo(result.yolo),
        ocr=serialize_ocr(result.ocr),
        whisper=serialize_whisper(result.transcription),
        rule_engine=serialize_rule_engine(result.rule_engine_results),
        insight=serialize_insight(result.ai_insight),
        modules=serialize_available_modules(result),
        scores=serialize_scores(result.hook_score, result.engagement_score, result.total_score)
    )
    
    logger.info("Estimated prompt tokens = %d", len(prompt) // 4)
    return prompt