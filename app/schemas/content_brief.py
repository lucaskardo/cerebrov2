from datetime import datetime

from pydantic import BaseModel


class ContentBriefCreate(BaseModel):
    opportunity_id: int
    objective: str
    target_segment: str
    primary_pain: str
    product_hook: str
    allowed_claims: list[str] = []
    excluded_claims: list[str] = []
    tone_guidance: str | None = None
    avoid_patterns: list[str] = []
    customer_voice: list[str] = []
    known: list[str] = []
    assumed: list[str] = []
    unknown: list[str] = []
    version: int = 1


class ContentBriefRead(BaseModel):
    id: int
    opportunity_id: int
    objective: str
    target_segment: str
    primary_pain: str
    product_hook: str
    allowed_claims: list[str]
    excluded_claims: list[str]
    tone_guidance: str | None
    avoid_patterns: list[str]
    customer_voice: list[str]
    known: list[str]
    assumed: list[str]
    unknown: list[str]
    version: int
    created_at: datetime

    model_config = {"from_attributes": True}
