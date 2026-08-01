import pandas as pd
import lightgbm as lgb
import joblib
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class TrainingPipeline:
    def __init__(self, data_path: Path = Path("backend/data/vision_dataset.csv")):
        self.data_path = data_path

    def train(self, model_save_path: Path = Path("backend/models/vision_model.pkl")) -> None:
        if not self.data_path.exists():
            logger.error(f"Dataset not found at {self.data_path}")
            return
        
        df = pd.read_csv(self.data_path)
        X = df.drop(columns=["label"])
        y = df["label"]
        
        model = lgb.LGBMClassifier(n_estimators=100, learning_rate=0.1)
        model.fit(X, y)
        
        model_save_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, model_save_path)
        logger.info(f"Model saved to {model_save_path}")
