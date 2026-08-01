import cv2
from pathlib import Path
from backend.logging_config import logger
from backend.services.video.frame_extractor import FrameExtractor

class ThumbnailGenerator:
    SUPPORTED = {".jpg", ".jpeg", ".png", ".webp"}

    def __init__(self, frame_extractor: FrameExtractor | None = None):
        self.frame_extractor = frame_extractor or FrameExtractor()

    def generate_thumbnail(self, video_path: str | Path, output_path: str | Path, second: float = 1.0) -> Path:
        path = Path(video_path).resolve()
        out_path = Path(output_path).resolve()
        
        if out_path.suffix.lower() not in self.SUPPORTED:
            raise ValueError(f"Unsupported thumbnail format: {out_path.suffix}")
        
        logger.info("Generating thumbnail for: %s at second %.2f", path.name, second)
        
        try:
            frame = self.frame_extractor.extract_frame_at_second(path, second)
            
            out_path.parent.mkdir(parents=True, exist_ok=True)
            
            params = []
            if out_path.suffix.lower() in {".jpg", ".jpeg"}:
                params = [cv2.IMWRITE_JPEG_QUALITY, 95]
            
            if cv2.imwrite(str(out_path), frame, params):
                logger.info("Thumbnail saved to: %s", out_path)
                return out_path
            else:
                raise IOError(f"Failed to save thumbnail to {out_path}")
                
        except Exception:
            logger.exception("Error generating thumbnail for %s", path)
            raise
