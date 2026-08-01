import logging
from pydantic import BaseModel

class BLIPResult(BaseModel):
    caption: str

class BLIPService:
    def __init__(self, model_name: str = "blip-image-captioning-base"):
        self.model_name = model_name
        self.logger = logging.getLogger(__name__)

    def generate_caption(self, frame_path: str) -> BLIPResult:
        """
        Menghasilkan caption otomatis untuk gambar menggunakan BLIP.
        """
        self.logger.info("Generating caption with BLIP model: %s", self.model_name)
        
        # Mock implementation
        return BLIPResult(
            caption="A group of hikers preparing a tent near the lake during sunset."
        )