from datetime import datetime

from pydantic import BaseModel


class PainPointCreate(BaseModel):
    segment_id: int
    description: str
    intensity_score: int | None = None


class PainPointRead(BaseModel):
    id: int
    segment_id: int
    description: str
    intensity_score: int | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
