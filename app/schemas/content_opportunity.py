from datetime import datetime

from pydantic import BaseModel

from app.core.enums import OpportunityType


class ContentOpportunityCreate(BaseModel):
    business_id: int
    title: str
    angle: str
    opportunity_type: OpportunityType
    target_segment_id: int
    primary_pain_point_id: int
    product_hook_claim_id: int
    business_goal_alignment: float
    confidence: float = 0.50
    why_this_opportunity: str
    score: float = 0.0


class ContentOpportunityRead(BaseModel):
    id: int
    business_id: int
    title: str
    angle: str
    opportunity_type: OpportunityType
    target_segment_id: int
    primary_pain_point_id: int
    product_hook_claim_id: int
    business_goal_alignment: float
    confidence: float
    why_this_opportunity: str
    score: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
