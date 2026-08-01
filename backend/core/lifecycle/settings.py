from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Final

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "MontainAI"

    DATABASE_URL: str = "mountain_ai.db"
    CACHE_DIR: str = "cache"

    MAX_ANALYSIS_WORKERS: int = 3

    YOLO_MODEL: str = "yolov8m.pt"
    YOLO_TRACKER: str = "backend/configs/bytetrack_custom.yaml"
    YOLO_PERSON_CONF: float = 0.45

    EASYOCR_GPU: bool = False

    HOOK_WEIGHT: float = 0.6
    ENGAGEMENT_WEIGHT: float = 0.4

    BRIGHTNESS_MIN: Final[int] = 50
    BRIGHTNESS_MAX: Final[int] = 200
    BRIGHTNESS_FYP_BONUS: Final[int] = 10

    BASE_HOOK_SCORE: Final[int] = 50

    PIPELINE_CONFIG: list[str] = [
        "hash", "cache_check", "metadata", "vision", "yolo", 
        "ocr", "score", "ai_insight", "cache_save", "repository_save"
    ]

    OLLAMA_URL: str = "http://localhost:11434/api/generate"
    OPENAI_API_KEY: str | None = None
    LLM_TEMPERATURE: float = 0.2
    LLM_MAX_TOKENS: int = 1000
    LLM_TIMEOUT: int = 120

    MINIO_ENDPOINT: str = "http://localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "mountain-videos"

settings = Settings()
