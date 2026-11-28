from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.schemas.ai import CropHealthCheckRequest, CropHealthCheckResponse
from app.services.agri_ai_service import agri_ai_service

router = APIRouter(prefix="/ai", tags=["Premium Agri-Tech AI"])


@router.post("/crop-health-check", response_model=CropHealthCheckResponse)
async def run_crop_health_check(
    payload: CropHealthCheckRequest,
    _current_user: CurrentUser,
) -> CropHealthCheckResponse:
    result = agri_ai_service.analyze_crop_health(
        image_url=payload.image_url,
        crop_type=payload.crop_type,
        hub_zone=payload.hub_zone,
        field_notes=payload.field_notes,
    )
    return CropHealthCheckResponse.model_validate(result)

