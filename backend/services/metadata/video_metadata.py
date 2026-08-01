import cv2
from dataclasses import dataclass
from pathlib import Path
from backend.logging_config import logger

from backend.models.video_metadata import VideoMetadata

class VideoMetadataExtractor:
    @staticmethod
    def extract(video_path: Path) -> VideoMetadata:
        if not video_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")

        logger.info("Reading metadata: %s", video_path)
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
            
        try:
            fps = max(float(cap.get(cv2.CAP_PROP_FPS)), 0.0)
                
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            if width <= 0 or height <= 0:
                raise ValueError("Invalid video resolution")
            if frame_count <= 0:
                raise ValueError("Video contains no frames")
                
            duration = frame_count / fps if fps > 0 else 0.0
            
            logger.debug(
                "fps=%.2f frames=%d duration=%.2f resolution=%dx%d",
                fps,
                frame_count,
                duration,
                width,
                height,
            )
            
            return VideoMetadata(
                duration=duration,
                fps=fps,
                width=width,
                height=height,
                frame_count=frame_count,
                filename=video_path.name,
                extension=video_path.suffix
            )
        except Exception:
            logger.exception("Failed to read metadata")
            raise
        finally:
            cap.release()