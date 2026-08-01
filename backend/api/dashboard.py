from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database.database import get_db
from ..models.video_cache_model import VideoCache

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    
    stats = db.query(
        func.count(VideoCache.hash).label("total_video"),
        func.sum(VideoCache.duration).label("total_duration"),
        func.avg(VideoCache.hook_score).label("avg_hook"),
        func.avg(VideoCache.fyp_score).label("avg_fyp"),
        func.sum(VideoCache.person_count).label("total_person"),
        func.sum(VideoCache.is_drone).label("total_drone"),
        func.sum(VideoCache.is_sunrise).label("total_sunrise"),
        func.sum(VideoCache.is_camping).label("total_camping"),
        func.sum(VideoCache.is_waterfall).label("total_waterfall"),
        func.sum(VideoCache.tent_count).label("total_tent"),
        func.sum(VideoCache.backpack_count).label("total_backpack"),
        func.sum(VideoCache.animal_count).label("total_animal"),
        func.sum(VideoCache.bicycle_count).label("total_bicycle"),
        func.count(VideoCache.hash).filter(VideoCache.created_at == today).label("today_count")
    ).first()

    return {
        "success": True,
        "message": "Data berhasil diambil",
        "data": {
            "total_video": stats.total_video or 0,
            "total_duration": round(stats.total_duration or 0, 0),
            "avg_hook_score": round(stats.avg_hook or 0, 1),
            "avg_fyp_score": round(stats.avg_fyp or 0, 1),
            "total_person": stats.total_person or 0,
            "total_drone": stats.total_drone or 0,
            "total_sunrise": stats.total_sunrise or 0,
            "total_camping": stats.total_camping or 0,
            "total_waterfall": stats.total_waterfall or 0,
            "total_tent": stats.total_tent or 0,
            "total_backpack": stats.total_backpack or 0,
            "total_animal": stats.total_animal or 0,
            "total_bicycle": stats.total_bicycle or 0,
            "today_count": stats.today_count or 0
        }
    }
