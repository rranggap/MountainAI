import cv2
import numpy as np
from typing import Dict

class ThumbnailScorer:
    def score(self, frame: np.ndarray) -> Dict[str, float]:
        """
        Menilai kualitas thumbnail berdasarkan:
        - Brightness
        - Blur (Laplacian variance)
        - Contrast
        """
        # Brightness
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        
        # Blur
        blur = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Contrast
        contrast = gray.std()
        
        # Normalisasi skor (0-100)
        brightness_score = min(100, (brightness / 128) * 100)
        blur_score = min(100, (blur / 500) * 100)
        contrast_score = min(100, (contrast / 50) * 100)
        
        total_score = (brightness_score * 0.3) + (blur_score * 0.4) + (contrast_score * 0.3)
        
        return {
            "brightness": brightness_score,
            "blur": blur_score,
            "contrast": contrast_score,
            "total": round(total_score, 2)
        }