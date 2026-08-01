from sqlalchemy import Column, Integer, String, Float
from ..database.database import Base

class VideoCache(Base):
    __tablename__ = "video_cache"

    hash = Column(String, primary_key=True)
    filename = Column(String)
    duration = Column(Float)
    fps = Column(Float)
    brightness = Column(Float)
    scene_count = Column(Integer)
    hook_score = Column(Integer)
    fyp_score = Column(Integer)
    caption = Column(String)
    vision_json = Column(String)
    object_json = Column(String)
    recommendation = Column(String)
    created_at = Column(String)
    is_sunrise = Column(Integer, default=0)
    is_camping = Column(Integer, default=0)
    is_drone = Column(Integer, default=0)
    is_waterfall = Column(Integer, default=0)
    person_count = Column(Integer, default=0)
    tent_count = Column(Integer, default=0)
    backpack_count = Column(Integer, default=0)
    animal_count = Column(Integer, default=0)
    bicycle_count = Column(Integer, default=0)
