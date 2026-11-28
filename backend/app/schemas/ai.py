from typing import Any

from pydantic import BaseModel, Field


class DetectedConditionItem(BaseModel):
    code: str
    label: str
    severity: str
    confidence: float


class CropHealthCheckRequest(BaseModel):
    image_url: str = Field(..., min_length=5, max_length=1000)
    crop_type: str = Field(default="spinach", max_length=100)
    hub_zone: str = Field(default="Thembisa", max_length=100)
    field_notes: str | None = Field(default=None, max_length=1000)


class CropHealthCheckResponse(BaseModel):
    analyzed_at: str
    image_url: str
    crop_type: str
    hub_zone: str
    health_status: str
    confidence_score: float
    canopy_vigor_index: float
    retail_quality_projection: str
    detected_conditions: list[DetectedConditionItem]
    recommended_actions: list[str]
    pipeline_metadata: dict[str, Any]
    advisory_disclaimer: str

