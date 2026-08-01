import joblib
import numpy as np
import os
from pathlib import Path
from .scene_types import SceneType

class ModelInference:
    def __init__(self, model_path: Path = Path("backend/models/vision_model.pkl")):
        self.model = None
        if model_path.exists():
            self.model = joblib.load(model_path)

    def predict(self, metrics: np.ndarray) -> SceneType:
        if self.model:
            idx = self.model.predict(metrics.reshape(1, -1))[0]
            return list(SceneType)[idx]
        return SceneType.UNKNOWN
