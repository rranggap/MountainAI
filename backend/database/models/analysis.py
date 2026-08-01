from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from backend.database.database import Base

class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    
    id = Column(Integer, primary_key=True, index=True)
    content_type = Column(String)
    result = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)