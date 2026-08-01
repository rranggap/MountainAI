import cv2
import numpy as np
import time
import yaml
import os
import threading
from queue import Queue
from ...models.vision_result import VisionResult
from .feature_exporter import FeatureExporter
from .color_analyzer import ColorAnalyzer
from .motion_analyzer import MotionAnalyzer
from .scene_detector import SceneDetector, FrameFeatures
from .quality_analyzer import QualityAnalyzer
from .score_calculator import ScoreCalculator
from .recommendation import RecommendationEngine

class VisionService:
    def __init__(self):
        config_path = os.path.join(os.path.dirname(__file__), "vision_config.yaml")
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)["vision"]
        
        self.color = ColorAnalyzer()
        self.motion = MotionAnalyzer()
        self.scene = SceneDetector(window=15)
        self.quality = QualityAnalyzer()
        self.scorer = ScoreCalculator(self.config)
        self.recommender = RecommendationEngine(self.config)
        self.exporter = FeatureExporter()
        
        self.IDEAL_BRIGHTNESS = self.config["brightness"]["ideal"]
        self.FRAME_STEP = self.config["frame"]["step"]
        self.FRAME_STEP_COLOR = self.config["frame"]["step_color"]

    def analyze(self, video_path: str, objects: dict) -> VisionResult:
        start_time = time.time()
        summary = objects.get("summary", {})
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        
        frame_queue: Queue[np.ndarray | None] = Queue(maxsize=30)
        result_queue: Queue[tuple] = Queue()
        
        reader = threading.Thread(target=self._reader, args=(cap, frame_queue), daemon=True)
        analyzer = threading.Thread(target=self._analyzer, args=(frame_queue, result_queue), daemon=True)
        
        reader.start()
        analyzer.start()
        
        metrics_res, scene_count, transition_count, frame_count, noise_avg, exposure_avg, wb_avg = result_queue.get()
        
        reader.join()
        analyzer.join()
        
        metrics = np.append(metrics_res, [scene_count, transition_count])
        
        from .vision_service_legacy import compute_confidences_legacy
        confs = compute_confidences_legacy(self, metrics, summary, objects, noise_avg, exposure_avg, wb_avg)
        
        self._export_features(video_path, metrics, summary, objects, confs)
        
        score = self.scorer.calculate_final_score(confs)
        recs = self.recommender.get_recommendations(confs, metrics, frame_count, fps, score)
        
        return self._build_result(confs, metrics, scene_count, transition_count, score, recs, start_time, fps, frame_count, width, height, noise_avg, exposure_avg, wb_avg)

    def _reader(self, cap: cv2.VideoCapture, frame_queue: Queue):
        idx = 0
        while True:
            ret, frame = cap.read()
            if not ret: break
            if idx % self.FRAME_STEP == 0:
                frame_queue.put(frame)
            idx += 1
        frame_queue.put(None)
        cap.release()

    def _analyzer(self, frame_queue: Queue, result_queue: Queue):
        metrics = np.zeros(9)
        noise_acc, exposure_acc, wb_acc = 0, 0, 0
        scene_count, transition_count = 0, 0
        frame_count = 0
        prev, prev_hist, prev_edge = None, None, None
        last_dominant = np.array([])
        
        while True:
            frame = frame_queue.get()
            if frame is None: break
            
            frame_small = cv2.resize(frame, (640, 360))
            gray = cv2.cvtColor(frame_small, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(frame_small, cv2.COLOR_BGR2HSV)
            
            curr_hist = self.color.get_hsv_hist(hsv.tobytes())
            curr_edge = self.scene.get_edge_hist(gray.tobytes())
            
            if frame_count % self.FRAME_STEP_COLOR == 0:
                last_dominant = self.color.get_dominant_colors(hsv)
            
            curr_metrics = np.array([
                np.mean(gray), np.std(gray), self.quality.get_blur_score(gray), hsv[:,:,1].mean(),
                0,
                np.sum(np.isin(last_dominant, range(5, 20))) / 3.0 if last_dominant.size > 0 else 0,
                np.sum(np.isin(last_dominant, range(20, 35))) / 3.0 if last_dominant.size > 0 else 0,
                np.sum((hsv[:,:,0] >= 35) & (hsv[:,:,0] <= 85) & (hsv[:,:,1] > 40)) / (frame_small.shape[0] * frame_small.shape[1]),
                np.sum((hsv[:,:,1] < 30) & (hsv[:,:,2] > 180)) / (frame_small.shape[0] * frame_small.shape[1])
            ])
            
            noise_acc += self.quality.get_noise_score(gray)
            exposure_acc += self.quality.get_exposure_score(gray)
            wb_acc += self.color.get_wb_score(hsv)
            
            if prev is not None:
                curr_metrics[4] = self.motion.get_motion_score(prev, gray)
                prev_feat = FrameFeatures(hist=prev_hist, edge=prev_edge, frame=prev)
                curr_feat = FrameFeatures(hist=curr_hist, edge=curr_edge, frame=gray)
                res = self.scene.detect_scene_change(prev_feat, curr_feat, self.config["scene"])
                if res == 1: scene_count += 1
                elif res == 2: transition_count += 1
            
            metrics += curr_metrics
            prev, prev_hist, prev_edge = gray.copy(), curr_hist, curr_edge
            frame_count += 1
        
        result_queue.put((metrics / max(frame_count, 1), scene_count, transition_count, frame_count, noise_acc / max(frame_count, 1), exposure_acc / max(frame_count, 1), wb_acc / max(frame_count, 1)))

    def _export_features(self, video_path: str, metrics: np.ndarray, summary: dict, objects: dict, confs: dict):
        fyp_score = confs.get("fyp", 0.0)
        hook_score = confs.get("hook", 0.0)
        self.exporter.export(video_path, metrics, summary, objects, {"fyp": fyp_score, "hook": hook_score})

    def _build_result(self, confs: dict, metrics: np.ndarray, scene_count: int, transition_count: int, score: float, recs: list, start_time: float, fps: float, frame_count: int, width: float, height: float, noise_avg: float, exposure_avg: float, wb_avg: float) -> VisionResult:
        from ...models.vision_result import DetectedObjects, DetectedObject, VisionMetrics, Recommendation
        
        def to_bool(val):
            if isinstance(val, bool): return val
            return str(val).lower() in ("true", "1", "yes")

        objects = DetectedObjects(
            sunrise=DetectedObject(detected=to_bool(confs["sunrise"][0]), confidence=round(float(confs["sunrise"][1]), 2)),
            camping=DetectedObject(detected=to_bool(confs["camping"][0]), confidence=round(float(confs["camping"][1]), 2)),
            drone=DetectedObject(detected=to_bool(confs["drone"][0]), confidence=round(float(confs["drone"][1]), 2)),
            waterfall=DetectedObject(detected=to_bool(confs["waterfall"][0]), confidence=round(float(confs["waterfall"][1]), 2))
        )
        
        metrics_obj = VisionMetrics(
            brightness=round(metrics[0], 2),
            contrast=round(metrics[1], 2),
            blur=round(metrics[2], 2),
            saturation=round(metrics[3], 2),
            motion=round(metrics[4], 2),
            noise=round(noise_avg, 2),
            exposure=round(exposure_avg, 2),
            wb=round(wb_avg, 2),
            scene_score=round(confs["scene"], 2),
            fyp=round(confs.get("fyp", 0.0), 2),
            hook=round(confs.get("hook", 0.0), 2)
        )
        
        rec_val = Recommendation.GOOD
        if isinstance(recs, list) and len(recs) > 0:
            if "excellent" in str(recs[0]).lower(): rec_val = Recommendation.EXCELLENT
            elif "poor" in str(recs[0]).lower(): rec_val = Recommendation.POOR
            elif "fair" in str(recs[0]).lower(): rec_val = Recommendation.FAIR
            
        return VisionResult(
            objects=objects,
            metrics=metrics_obj,
            scene_count=scene_count,
            transition_count=transition_count,
            score=int(score),
            recommendation=rec_val,
            summary="Analysis complete"
        )