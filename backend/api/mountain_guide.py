import logging
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ..dependencies import get_mountain_guide_service
from ..services.mountain_guide_service import MountainGuideService

router = APIRouter(prefix="/mountain", tags=["mountain"])
logger = logging.getLogger("mountain_ai")


class GuideRequest(BaseModel):
    mountain_name: str = Field(..., description="Nama gunung atau bukit tujuan")
    current_location: str = Field(..., description="Lokasi keberangkatan")
    transport_preference: str = Field("Campuran", description="Preferensi transportasi (Darat/Udara/Campuran)")


@router.post("/guide")
async def generate_mountain_guide(
    req: GuideRequest,
    service: MountainGuideService = Depends(get_mountain_guide_service),
):
    """Endpoint untuk menghasilkan panduan lengkap perjalanan & pendakian gunung/bukit."""
    logger.info(
        "Mountain guide endpoint called for %s from %s",
        req.mountain_name,
        req.current_location,
    )
    try:
        result = service.generate_guide(
            mountain_name=req.mountain_name,
            current_location=req.current_location,
            transport_preference=req.transport_preference,
        )
        return {
            "success": True,
            "data": result,
        }
    except Exception as e:
        logger.exception("Gagal menghasilkan panduan gunung")
        raise HTTPException(status_code=500, detail=str(e))