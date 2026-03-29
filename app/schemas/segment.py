from datetime import datetime

from pydantic import BaseModel


class SegmentCreate(BaseModel):
    business_id: int
    name: str
    description: str | None = None


class SegmentRead(BaseModel):
    id: int
    business_id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
