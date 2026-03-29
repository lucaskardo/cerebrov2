from datetime import datetime

from pydantic import BaseModel

from app.core.enums import PreferenceType


class FounderPreferenceCreate(BaseModel):
    business_id: int
    pref_type: PreferenceType
    value: str


class FounderPreferenceRead(BaseModel):
    id: int
    business_id: int
    pref_type: PreferenceType
    value: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
