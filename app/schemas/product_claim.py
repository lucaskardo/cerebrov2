from datetime import datetime

from pydantic import BaseModel


class ProductClaimCreate(BaseModel):
    product_id: int
    claim_text: str
    status: str
    confidence: float | None = None


class ProductClaimRead(BaseModel):
    id: int
    product_id: int
    claim_text: str
    status: str
    confidence: float | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
