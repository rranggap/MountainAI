from copy import deepcopy
from typing import Any

import numpy as np

from backend.plugins.base import BasePlugin


class YoloDetector(BasePlugin):
    """
    Object detector.

    Saat ini masih menggunakan placeholder.
    Nantinya dapat diganti menggunakan:
    - Ultralytics YOLO
    - OpenCV DNN
    - ONNX Runtime
    - TensorRT
    """

    DEFAULT_RESULT = [
        {
            "label": "tenda",
            "confidence": 0.95,
            "bbox": None,
        },
        {
            "label": "pendaki",
            "confidence": 0.91,
            "bbox": None,
        },
    ]

    def get_name(self) -> str:
        return "yolo_detector"

    def execute(self, frame: np.ndarray) -> list[dict[str, Any]]:
        if frame is None:
            raise ValueError("Frame cannot be None")

        if frame.size == 0:
            raise ValueError("Frame is empty")

        # TODO:
        # model.predict(frame)

        return deepcopy(self.DEFAULT_RESULT)
