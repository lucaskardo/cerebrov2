from datetime import datetime

from pydantic import BaseModel

from app.core.enums import ClaimStatus, ClaimType


class ProductClaimCreate(BaseModel):
    product_id: int
    claim_text: str
    claim_type: ClaimType
    status: ClaimStatus
    confidence: float | None = None


class ProductClaimRead(BaseModel):
    id: int
    product_id: int
    claim_text: str
    claim_type: ClaimType
    status: ClaimStatus
    confidence: float | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
