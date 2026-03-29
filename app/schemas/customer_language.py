from datetime import datetime

from pydantic import BaseModel


class CustomerLanguageCreate(BaseModel):
    segment_id: int
    phrase: str


class CustomerLanguageRead(BaseModel):
    id: int
    segment_id: int
    phrase: str
    created_at: datetime

    model_config = {"from_attributes": True}
