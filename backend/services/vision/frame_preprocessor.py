import cv2
import numpy as np
from dataclasses import dataclass
from typing import Final
from .scene_detector import Frame

DEFAULT_FRAME_SIZE: Final = (640, 360)

@dataclass(frozen=True, slots=True)
class PreparedFrame:
    gray: Frame
    hsv: Frame

class FramePreprocessor:
    def process(self, frame: Frame) -> PreparedFrame:
        frame_small = cv2.resize(frame, DEFAULT_FRAME_SIZE, interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(frame_small, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(frame_small, cv2.COLOR_BGR2HSV)
        return PreparedFrame(gray=gray, hsv=hsv)