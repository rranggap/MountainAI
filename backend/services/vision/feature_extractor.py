from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from .color_analyzer import ColorAnalyzer
from .quality_analyzer import QualityAnalyzer
from .scene_detector import SceneDetector, Histogram, Frame

@dataclass(frozen=True, slots=True)
class ExtractedFeatures:
    hist: Histogram
    edge: Histogram
    blur: float
    noise: float
    wb: float
    exposure: float

class FeatureExtractor:
    def __init__(
        self, 
        color: ColorAnalyzer | None = None, 
        quality: QualityAnalyzer | None = None,
        scene: SceneDetector | None = None
    ):
        self.color = color or ColorAnalyzer()
        self.quality = quality or QualityAnalyzer()
        self.scene = scene or SceneDetector()

    def extract(self, executor: ThreadPoolExecutor, gray: Frame, hsv: Frame) -> ExtractedFeatures:
        hist_f = executor.submit(self.color.get_hsv_hist, hsv)
        edge_f = executor.submit(self.scene.get_edge_hist, gray)
        blur_f = executor.submit(self.quality.get_blur_score, gray)
        noise_f = executor.submit(self.quality.get_noise_score, gray)
        wb_f = executor.submit(self.color.get_wb_score, hsv)
        exp_f = executor.submit(self.quality.get_exposure_score, gray)
        
        return ExtractedFeatures(
            hist=hist_f.result(),
            edge=edge_f.result(),
            blur=blur_f.result(),
            noise=noise_f.result(),
            wb=wb_f.result(),
            exposure=exp_f.result()
        )