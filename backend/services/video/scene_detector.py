import cv2
import numpy as np
from pathlib import Path
from dataclasses import dataclass
from typing import List
from backend.logging_config import logger
from backend.services.video.frame_extractor import FrameExtractor

@dataclass(slots=True)
class Scene:
    start: float
    end: float
    duration: float

class SceneDetector:
    DEFAULT_THRESHOLD = 30.0
    DEFAULT_INTERVAL = 1

    def __init__(self, frame_extractor: FrameExtractor | None = None, threshold: float = DEFAULT_THRESHOLD):
        if threshold <= 0:
            raise ValueError("Threshold must be greater than 0.")
        self.frame_extractor = frame_extractor or FrameExtractor()
        self.threshold = threshold

    def _compute_difference(self, frame1: np.ndarray, frame2: np.ndarray) -> float:
        gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
        diff = cv2.absdiff(gray1, gray2)
        return float(np.mean(diff))

    def detect_scenes(self, video_path: str | Path, interval: int = DEFAULT_INTERVAL) -> List[Scene]:
        if interval <= 0:
            raise ValueError("Interval must be greater than 0.")
        path = Path(video_path).resolve()
        logger.info("Detecting scenes in: %s", path.name)
        
        # Note: In future, get metadata from FrameExtractor to avoid double-open
        cap = cv2.VideoCapture(str(path))
        try:
            if not cap.isOpened():
                raise ValueError(f"Could not open video: {path}")
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            duration = total_frames / fps if fps > 0 else 0.0
        finally:
            cap.release()

        scenes = []
        prev_frame = None
        start_time = 0.0
        
        try:
            for idx, frame in enumerate(self.frame_extractor.extract_frames(path, interval)):
                if prev_frame is not None:
                    score = self._compute_difference(prev_frame, frame)
                    
                    if score > self.threshold:
                        end_time = (idx * interval) / fps if fps > 0 else 0.0
                        scenes.append(Scene(start_time, end_time, max(0.0, end_time - start_time)))
                        start_time = end_time
                
                prev_frame = frame
            
            scenes.append(Scene(start_time, duration, max(0.0, duration - start_time)))
            
            if scenes:
                avg_duration = sum(s.duration for s in scenes) / len(scenes)
                logger.info("Detected %d scenes (avg %.2f sec)", len(scenes), avg_duration)
            
            return scenes
            
        except Exception:
            logger.exception("Error detecting scenes in %s", path)
            raise
