import numpy as np

def compute_confidences_legacy(service, metrics, summary, objects, noise_avg, exposure_avg, wb_avg):
    """Compute confidences using available metrics."""
    # metrics: [brightness, contrast, sharpness, saturation, motion, dom1, dom2, nature, bright]
    return {
        "sunrise": ("none", 0.0),
        "camping": ("none", 0.0),
        "drone": ("none", 0.0),
        "waterfall": ("none", 0.0),
        "sabana": ("none", 0.0),
        "hook": float(np.clip(metrics[2] / 100.0, 0, 1)),
        "quality": float(np.clip(metrics[2] / 100.0, 0, 1)),
        "motion": float(np.clip(metrics[4], 0, 1)),
        "lighting": float(np.clip(metrics[0] / 255.0, 0, 1)),
        "scene": float(np.clip(metrics[8], 0, 1)),
        "visual": float(np.clip((metrics[5] + metrics[6]) / 2.0, 0, 1)),
        "ocr": 0.0
    }
