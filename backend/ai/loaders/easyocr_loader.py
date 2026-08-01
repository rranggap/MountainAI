import easyocr
import torch
from .base_loader import BaseLoader
from backend.core.lifecycle.settings import settings

class EasyOCRLoader(BaseLoader):
    def __init__(self):
        super().__init__("easyocr")
        self.lang_list = getattr(settings, "EASYOCR_LANGS", ["id", "en"])

    def load(self):
        import psutil
        gpu = torch.cuda.is_available()
        model = easyocr.Reader(self.lang_list, gpu=gpu)
        device = "cuda" if gpu else "cpu"
        
        process = psutil.Process()
        memory = process.memory_info().rss / 1024 / 1024
        
        self.update_metadata(
            model_name="easyocr",
            version=getattr(easyocr, "__version__", "unknown"),
            device=device,
            memory_mb=round(memory, 2)
        )
        return model
