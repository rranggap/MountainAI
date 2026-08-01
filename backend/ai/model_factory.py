from typing import Any, Dict, Type
from backend.ai.loaders.whisper_loader import Whisper
from backend.ai.loaders.yolo_loader import Yolo
from backend.ai.loaders.easyocr_loader import EasyOCR

class ModelFactory:
    _models: Dict[str, Type] = {
        "whisper": Whisper,
        "yolo": Yolo,
        "easyocr": EasyOCR
    }

    @staticmethod
    def create(model_name: str, **kwargs) -> Any:
        model_cls = ModelFactory._models.get(model_name.lower())
        if not model_cls:
            raise ValueError(f"Model {model_name} not found")
        return model_cls(**kwargs)