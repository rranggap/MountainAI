import cv2
import logging
import numpy as np
from pathlib import Path
from typing import Generator, Union

logger = logging.getLogger(__name__)

class FrameExtractor:
    """
    Extract sampled frames from a video.

    A generator approach is used to adhere to Single Responsibility Principle,
    allowing the consumer to handle threading and queue management.
    """
    def __init__(self, step: int = 1):
        if step <= 0:
            raise ValueError("Frame step must be greater than zero.")
        self.step = step

    def extract(self, video_path: Union[str, Path]) -> Generator[np.ndarray, None, None]:
        """
        Yield sampled frames from the video.
        
        Args:
            video_path: Path to the video file.
            
        Yields:
            np.ndarray: The extracted frame.
        """
        path = str(video_path)
        cap = cv2.VideoCapture(path)
        
        if not cap.isOpened():
            raise FileNotFoundError(f"Could not open video file: {path}")
            
        logger.info("Opening video: %s", path)
        
        frame_index = 0
        processed_frames = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_index % self.step == 0:
                    yield frame
                    processed_frames += 1
                
                frame_index += 1
        finally:
            cap.release()
            logger.info("Finished extracting. Extracted %d frames.", processed_frames)