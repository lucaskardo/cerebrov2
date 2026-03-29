from datetime import datetime

from pydantic import BaseModel

from app.core.enums import BeliefUpdateType


class BeliefUpdateRead(BaseModel):
    id: int
    business_id: int
    feedback_id: int | None
    update_type: BeliefUpdateType
    entity_changed: str
    old_value: str | None
    new_value: str | None
    reason: str
    created_at: datetime

    model_config = {"from_attributes": True}
