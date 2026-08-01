import logging
import numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from typing import TypeAlias, TypedDict
from numpy.typing import NDArray
from dataclasses import dataclass

from .frame_extractor import FrameExtractor
from .frame_preprocessor import FramePreprocessor
from .feature_extractor import FeatureExtractor, ExtractedFeatures
from .feature_aggregator import FeatureAggregator, AggregatedVisionMetrics
from .motion_analyzer import MotionAnalyzer
from .scene_detector import SceneDetector, SceneResult, FrameFeatures, SceneWeights, SceneThreshold
from .vision_metrics import VisionMetrics

logger = logging.getLogger(__name__)

Frame: TypeAlias = NDArray[np.uint8]

class FrameConfig(TypedDict):
    step: int

class SceneConfig(TypedDict):
    window: int
    weights: SceneWeights
    threshold: SceneThreshold

class ThreadConfig(TypedDict):
    workers: int

class VideoAnalyzerConfig(TypedDict):
    frame: FrameConfig
    scene: SceneConfig
    thread: ThreadConfig

@dataclass(frozen=True, slots=True)
class ProcessedFrame:
    metrics: VisionMetrics
    scene: SceneResult
    frame: FrameFeatures

class VideoAnalyzer:
    __slots__ = (
        "config",
        "worker_count",
        "scene_cfg",
        "extractor",
        "preprocessor",
        "feature_extractor",
        "motion",
        "scene",
    )

    def __init__(
        self, 
        config: VideoAnalyzerConfig,
        extractor: FrameExtractor | None = None,
        preprocessor: FramePreprocessor | None = None,
        feature_extractor: FeatureExtractor | None = None,
        motion: MotionAnalyzer | None = None,
        scene: SceneDetector | None = None,
    ):
        self.config = config
        workers, step, window = self._validate_config(config)
        
        self.worker_count = workers
        self.scene_cfg: SceneConfig = config["scene"]
        self.extractor = extractor or FrameExtractor(step=step)
        self.preprocessor = preprocessor or FramePreprocessor()
        self.feature_extractor = feature_extractor or FeatureExtractor()
        self.motion = motion or MotionAnalyzer()
        self.scene = scene or SceneDetector(window=window)

    @staticmethod
    def _validate_config(config: VideoAnalyzerConfig) -> tuple[int, int, int]:
        workers = config["thread"]["workers"]
        step = config["frame"]["step"]
        window = config["scene"]["window"]

        if workers <= 0:
            raise ValueError("thread.workers must be > 0")
        if step <= 0:
            raise ValueError("frame.step must be > 0")
        if window <= 0:
            raise ValueError("scene.window must be > 0")

        return workers, step, window

    def _build_metrics(self, gray: Frame, hsv: Frame, features: ExtractedFeatures, motion: float, scene: SceneResult) -> VisionMetrics:
        return VisionMetrics(
            brightness=float(gray.mean()),
            contrast=float(gray.std()),
            blur=float(features.blur),
            saturation=float(hsv[:, :, 1].mean()),
            motion=float(motion),
            noise=float(features.noise),
            exposure=float(features.exposure),
            wb=float(features.wb),
            scene_score=float(scene)
        )

    def _process_frame(self, executor: ThreadPoolExecutor, frame: Frame, prev: FrameFeatures | None) -> ProcessedFrame:
        prepared = self.preprocessor.process(frame)
        features = self.feature_extractor.extract(executor, prepared.gray, prepared.hsv)
        motion = self.motion.get_motion_score(prev.frame if prev else None, prepared.gray)
        
        curr = FrameFeatures(hist=features.hist, edge=features.edge, frame=prepared.gray)
        scene = self.scene.detect_scene_change(prev, curr, self.scene_cfg) if prev else SceneResult.UNCHANGED
        
        metrics = self._build_metrics(prepared.gray, prepared.hsv, features, motion, scene)
        return ProcessedFrame(metrics, scene, curr)

    def analyze(self, video_path: Path) -> AggregatedVisionMetrics:
        if not video_path.is_file():
            raise FileNotFoundError(f"Video not found: {video_path}")
            
        logger.info("Analyzing video: %s", video_path)
        prev: FrameFeatures | None = None
        scene_count, transition_count = 0, 0
        aggregator = FeatureAggregator()
        
        with ThreadPoolExecutor(max_workers=self.worker_count) as executor:
            for index, frame in enumerate(self.extractor.extract(video_path), start=1):
                res = self._process_frame(executor, frame, prev)
                
                if res.scene is SceneResult.SCENE: scene_count += 1
                elif res.scene is SceneResult.TRANSITION: transition_count += 1
                
                aggregator.update(res.metrics.to_array())
                prev = res.frame
                
                if index % 50 == 0:
                    logger.debug(
                        "Frame=%d Motion=%.2f Blur=%.2f Scene=%s",
                        index,
                        res.metrics.motion,
                        res.metrics.blur,
                        res.scene.name,
                    )
            
        result = aggregator.get_aggregated(scene_count, transition_count)
        logger.info(
            "Video=%s Frames=%d Scenes=%d Transitions=%d AvgMotion=%.2f",
            video_path.name,
            index,
            result.scene_count,
            result.transition_count,
            result.motion,
        )
        return result
