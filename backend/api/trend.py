"""API Router — Tren viral konten pendakian & sound TikTok."""

from fastapi import APIRouter, Depends, Query, HTTPException

from ..dependencies import get_trend_hunter
from ..services.trend_hunter_service import TrendHunterService

router = APIRouter(prefix="/api", tags=["Trends"])


@router.get("/trends")
async def get_trends(hunter: TrendHunterService = Depends(get_trend_hunter)):
    """Ringkasan harian: sound viral, destinasi populer, gaya konten trending."""
    try:
        return hunter.get_daily_trends()
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/trends/sounds")
async def get_viral_sounds(hunter: TrendHunterService = Depends(get_trend_hunter)):
    """Sound/musik TikTok yang sedang viral untuk konten pendakian."""
    try:
        return hunter.get_viral_sounds()
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/trends/hiking")
async def get_viral_hiking(hunter: TrendHunterService = Depends(get_trend_hunter)):
    """Referensi konten pendakian yang sedang viral di TikTok/Instagram."""
    try:
        return hunter.get_viral_hiking_content()
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/trends/strategy")
async def get_content_strategy(
    topic: str = Query("pendakian gunung", description="Topik konten"),
    hunter: TrendHunterService = Depends(get_trend_hunter),
):
    """Strategi konten AI 7 hari berdasarkan tren terkini."""
    try:
        return hunter.get_content_strategy(topic=topic)
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
