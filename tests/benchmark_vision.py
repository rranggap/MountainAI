import time
import numpy as np
import cv2
from backend.services.vision.video_analyzer import VideoAnalyzer

def run_benchmark(width, height, fps):
    config = {
        "frame": {"step": 1},
        "scene": {"window": 15}
    }
    analyzer = VideoAnalyzer(config)
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    
    start = time.time()
    # Simulate 1 second of video
    for _ in range(fps):
        analyzer._process_frame(frame, None, None, None)
    end = time.time()
    
    print(f"Benchmark {width}x{height} @ {fps}fps: {end - start:.4f}s")

if __name__ == "__main__":
    run_benchmark(1920, 1080, 30)
    run_benchmark(1280, 720, 30)
    run_benchmark(3840, 2160, 30)