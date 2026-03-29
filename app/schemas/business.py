from datetime import datetime

from pydantic import BaseModel


class BusinessCreate(BaseModel):
    name: str
    description: str | None = None


class BusinessRead(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
