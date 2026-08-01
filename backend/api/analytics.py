from fastapi import APIRouter, Depends, HTTPException, status
from typing import Any, Dict
from ..dependencies import get_analytics_service
from ..services.analytics.analytics_service import AnalyticsService
from ..logging_config import logger

router = APIRouter(prefix="/api", tags=["Analytics"])

from ..schemas.responses import ResponseModel

AnalyticsData = Dict[str, Any]
AnalyticsResponse = ResponseModel[AnalyticsData]

@router.get(
    "/analytics",
    response_model=AnalyticsResponse,
    status_code=status.HTTP_200_OK,
    summary="Performance Analytics",
    description=(
        "Mengambil ringkasan analytics berdasarkan seluruh "
        "hasil pemrosesan video."
    ),
    response_model_exclude_none=True,
    response_model_by_alias=True,
    responses={
        status.HTTP_200_OK: {"description": "Analytics berhasil diambil"},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Internal Server Error"}
    }
)
async def get_analytics(
    analytics_service: AnalyticsService = Depends(get_analytics_service)
) -> AnalyticsResponse:
    """
    Retrieve overall video performance analytics.

    Returns:
        ResponseModel containing aggregated analytics data.
    """
    try:
        insights = analytics_service.get_performance_insights()
        return AnalyticsResponse(
            success=True,
            message="Data berhasil diambil",
            data=insights
        )
    except Exception as exc:
        logger.exception(
            "Analytics failed: %s",
            exc
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
