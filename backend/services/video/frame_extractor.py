import cv2
from pathlib import Path
from typing import Generator
import numpy as np
from backend.logging_config import logger

class FrameExtractor:
    def extract_frames(self, video_path: str | Path, interval: int = 1) -> Generator[np.ndarray, None, None]:
        if interval <= 0:
            raise ValueError("Interval must be greater than 0.")
        path = Path(video_path).resolve()
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        logger.info("Extracting frames from: %s with interval %d", path, interval)
        cap = cv2.VideoCapture(str(path))
        try:
            if not cap.isOpened():
                raise ValueError(f"Could not open video: {path}")
            
            frame_idx = 0
            yielded = 0
            while True:
                success, frame = cap.read()
                if not success:
                    break
                
                if frame_idx % interval == 0:
                    yield frame
                    yielded += 1
                
                frame_idx += 1
            logger.info("Finished extracting %d frames from %s", yielded, path.name)
        except Exception:
            logger.exception("Error extracting frames from %s", path)
            raise
        finally:
            cap.release()

    def extract_frame_at_second(self, video_path: str | Path, second: float) -> np.ndarray:
        path = Path(video_path).resolve()
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        cap = cv2.VideoCapture(str(path))
        try:
            if not cap.isOpened():
                raise ValueError(f"Could not open video: {path}")
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_idx = int(second * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            
            success, frame = cap.read()
            if not success:
                raise ValueError(f"Could not read frame at second {second}")
            return frame
        except Exception:
            logger.exception("Error extracting frame at second %f from %s", second, path)
            raise
        finally:
            cap.release()
