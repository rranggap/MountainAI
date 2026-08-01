from backend.services.vision.video_metadata import get_video_metadata
from backend.services.vision.thumbnail_picker import pick_best_thumbnail
from backend.services.vision.ai_creator import generate_content_package
from backend.services.vision.fyp_coach import analyze_fyp_potential

def run_auto_creator(video_path, topic):
    # 1. Analisis Metadata
    metadata = get_video_metadata(video_path)
    
    # 2. Pilih Thumbnail
    thumbnail = pick_best_thumbnail(video_path)
    
    # 3. Generate Konten
    content = generate_content_package({"topic": topic})
    
    # 4. Analisis FYP (Simulasi metrik)
    metrics = {"hook": 85, "visual": 90, "lighting": 88, "composition": 82, "movement": 84, "subtitle": 78, "pacing": 75}
    coach = analyze_fyp_potential(metrics)
    
    return {
        "metadata": metadata,
        "thumbnail": thumbnail,
        "content": content,
        "coach": coach,
        "status": "Project Saved"
    }