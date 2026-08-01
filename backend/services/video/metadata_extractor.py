import cv2
from pathlib import Path
from backend.models.video_metadata import VideoMetadata
from backend.logging_config import logger

class MetadataExtractor:
    def extract(self, video_path: str | Path) -> VideoMetadata:
        path = Path(video_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        logger.info("Extract metadata: %s", path)
        cap = cv2.VideoCapture(str(path))
        try:
            if not cap.isOpened():
                raise ValueError(f"Could not open video: {path}")
                
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            duration = frame_count / fps if fps > 0 else 0
            if width > height:
                orientation = "landscape"
            elif height > width:
                orientation = "portrait"
            else:
                orientation = "square"
            
            metadata = VideoMetadata(
                duration=duration,
                fps=fps,
                width=width,
                height=height,
                frame_count=int(frame_count),
                codec="unknown",
                bitrate=0,
                orientation=orientation,
                file_size=path.stat().st_size,
                filename=path.name,
                extension=path.suffix.lower().removeprefix(".")
            )
            logger.info(
                "Metadata extracted: %s (%dx%d %.2f fps)",
                path.name,
                width,
                height,
                fps,
            )
            return metadata
        finally:
            cap.release()
