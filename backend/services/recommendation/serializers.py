import textwrap
from backend.core.lifecycle.settings import settings
from backend.models.video_metadata import VideoMetadata
from backend.models.vision_result import VisionResult
from backend.models.yolo_result import YOLODetectionResult
from backend.models.ocr_result import OCRResult
from backend.models.whisper_result import WhisperResult
from backend.models.ai_insight import AIInsight

def serialize_metadata(metadata: VideoMetadata) -> str:
    return f"Duration : {metadata.duration} s\nFPS : {metadata.fps}\nResolution : {metadata.width}x{metadata.height}".strip()

def serialize_vision(vision: VisionResult) -> str:
    metrics = vision.metrics
    return f"""
Brightness : {metrics.brightness}
Sharpness : {metrics.sharpness}
Color Score : {metrics.color_score}
Scene Changes : {metrics.scene_count}
Motion Score : {metrics.motion_score}
""".strip()

def serialize_yolo(yolo: YOLODetectionResult) -> str:
    if not yolo or not yolo.summary:
        return "No objects detected"
    objects = sorted(yolo.summary.items(), key=lambda x: x[1].count, reverse=True)[:10]
    return "\n".join(
        f"- {name}: count={obj.count}, avg_conf={obj.avg_confidence:.2f}, max_conf={obj.max_confidence:.2f}"
        for name, obj in objects
    )

def serialize_ocr(ocr: OCRResult) -> str:
    if not ocr or not ocr.summary:
        return "No text detected"
    return textwrap.shorten("\n".join(ocr.summary), width=1000, placeholder="...")

def serialize_whisper(transcription: WhisperResult) -> str:
    if not transcription:
        return "Audio : unavailable"
    return textwrap.shorten(transcription.text, width=settings.LLM_TRANSCRIPT_LIMIT, placeholder="...")

def serialize_rule_engine(results: list[str]) -> str:
    if not results:
        return "No rules triggered"
    return "\n".join(f"- {rule}" for rule in results)

def serialize_insight(insight: AIInsight) -> str:
    return insight.text if insight else "None"

def serialize_scores(hook: float, engagement: float, total: float) -> str:
    return f"Hook Score : {hook}\nEngagement : {engagement}\nOverall : {total}".strip()

def serialize_available_modules(result) -> str:
    modules = {name: getattr(result, name) is not None for name in settings.AVAILABLE_AI_MODULES}
    return "\n".join(f"{'✓' if active else '✗'} {name.capitalize()}" for name, active in modules.items())