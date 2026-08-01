from backend.services.pipeline.steps import (
    HashVideoStep,
    CacheCheckStep,
    MetadataStep,
    VisionStep,
    YOLOStep,
    OCRStep,
    ScoreStep,
    AIInsightStep,
    CacheSaveStep,
    RepositorySaveStep,
)

# Mapping nama step ke class
PIPELINE_STEPS = {
    "hash": HashVideoStep,
    "cache_check": CacheCheckStep,
    "metadata": MetadataStep,
    "vision": VisionStep,
    "yolo": YOLOStep,
    "ocr": OCRStep,
    "score": ScoreStep,
    "ai_insight": AIInsightStep,
    "cache_save": CacheSaveStep,
    "repository_save": RepositorySaveStep,
}
