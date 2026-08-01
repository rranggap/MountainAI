from backend.services.pipeline.pipeline_registry import pipeline_registry
from backend.services.pipeline.steps import (
    HashVideoStep, CacheCheckStep, MetadataStep, VisionStep,
    YOLOStep, OCRStep, ScoreStep, AIInsightStep,
    CacheSaveStep, RepositorySaveStep,
)

def bootstrap_pipeline():
    # Registry netral, pendaftaran eksplisit di sini
    pipeline_registry.register("hash", HashVideoStep)
    pipeline_registry.register("cache_check", CacheCheckStep)
    pipeline_registry.register("metadata", MetadataStep)
    pipeline_registry.register("vision", VisionStep)
    pipeline_registry.register("yolo", YOLOStep)
    pipeline_registry.register("ocr", OCRStep)
    pipeline_registry.register("score", ScoreStep)
    pipeline_registry.register("ai_insight", AIInsightStep)
    pipeline_registry.register("cache_save", CacheSaveStep)
    pipeline_registry.register("repository_save", RepositorySaveStep)