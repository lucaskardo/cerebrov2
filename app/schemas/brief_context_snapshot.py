from datetime import datetime

from pydantic import BaseModel


class BriefContextSnapshotCreate(BaseModel):
    brief_id: int
    segment_id: int
    pain_point_ids: list[int] = []
    claim_ids: list[int] = []
    preference_ids: list[int] = []
    customer_language_ids: list[int] = []
    evidence_ids: list[int] = []
    claim_confidences: dict[str, float] = {}
    opportunity_confidence: float


class BriefContextSnapshotRead(BaseModel):
    id: int
    brief_id: int
    segment_id: int
    pain_point_ids: list[int]
    claim_ids: list[int]
    preference_ids: list[int]
    customer_language_ids: list[int]
    evidence_ids: list[int]
    claim_confidences: dict[str, float]
    opportunity_confidence: float
    created_at: datetime

    model_config = {"from_attributes": True}
