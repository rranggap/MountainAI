import whisper
from .base_loader import BaseLoader
from backend.ai.registry.model_registry import ModelRegistry, ModelState
from backend.core.lifecycle.settings import settings

class WhisperLoader(BaseLoader):
    def __init__(self):
        super().__init__("whisper")
        self.model_name = getattr(settings, "WHISPER_MODEL", "base")

    def load(self):
        import psutil
        model = whisper.load_model(self.model_name)
        
        process = psutil.Process()
        memory = process.memory_info().rss / 1024 / 1024
        
        self.update_metadata(
            model_name=self.model_name,
            version=getattr(whisper, "__version__", "unknown"),
            device=str(model.device),
            memory_mb=round(memory, 2)
        )
        return model