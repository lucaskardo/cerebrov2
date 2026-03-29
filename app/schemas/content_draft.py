from datetime import datetime

from pydantic import BaseModel


class ContentDraftCreate(BaseModel):
    brief_id: int
    body: str
    adapter_type: str
    model_version: str | None = None


class ContentDraftRead(BaseModel):
    id: int
    brief_id: int
    body: str
    adapter_type: str
    model_version: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
