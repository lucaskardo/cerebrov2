from datetime import datetime

from pydantic import BaseModel

from app.core.enums import EvidenceType


class EvidenceCreate(BaseModel):
    business_id: int
    evidence_type: EvidenceType
    content: str
    source_ref: str | None = None


class EvidenceRead(BaseModel):
    id: int
    business_id: int
    evidence_type: EvidenceType
    content: str
    source_ref: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
