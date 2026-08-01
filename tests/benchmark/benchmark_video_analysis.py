import time
import logging
from pathlib import Path
from backend.services.analysis.video_analysis_service import VideoAnalysisService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_benchmark(video_path: str):
    video = Path(video_path)
    service = VideoAnalysisService()
    
    start_total = time.perf_counter()
    
    # This is a simplified benchmark structure
    # In a real scenario, we would instrument the service methods
    result = service.analyze(video)
    
    end_total = time.perf_counter()
    
    logger.info(f"TOTAL: {end_total - start_total:.2f} s")

if __name__ == "__main__":
    run_benchmark("tests/sample.mp4")