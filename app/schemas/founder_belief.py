from datetime import datetime

from pydantic import BaseModel

from app.core.enums import BeliefStatus


class FounderBeliefCreate(BaseModel):
    business_id: int
    belief_text: str
    status: BeliefStatus = BeliefStatus.UNVALIDATED


class FounderBeliefRead(BaseModel):
    id: int
    business_id: int
    belief_text: str
    status: BeliefStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
