from datetime import datetime

from pydantic import BaseModel

from app.core.enums import FeedbackReasonType, FeedbackVerdict


class FounderFeedbackCreate(BaseModel):
    draft_id: int
    brief_id: int
    verdict: FeedbackVerdict
    reason_type: FeedbackReasonType = FeedbackReasonType.NONE
    comment: str | None = None
    optional_edit: str | None = None


class FounderFeedbackRead(BaseModel):
    id: int
    draft_id: int
    brief_id: int
    verdict: FeedbackVerdict
    reason_type: FeedbackReasonType
    comment: str | None
    optional_edit: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
