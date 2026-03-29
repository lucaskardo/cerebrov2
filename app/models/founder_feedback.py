from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import FeedbackReasonType, FeedbackVerdict
from app.db.base import Base


class FounderFeedback(Base):
    """Append-only. No update/delete at router or service layer."""

    __tablename__ = "founder_feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    draft_id: Mapped[int] = mapped_column(Integer, ForeignKey("content_draft.id"), nullable=False)
    brief_id: Mapped[int] = mapped_column(Integer, ForeignKey("content_brief.id"), nullable=False)
    verdict: Mapped[FeedbackVerdict] = mapped_column(Enum(FeedbackVerdict), nullable=False)
    reason_type: Mapped[FeedbackReasonType] = mapped_column(
        Enum(FeedbackReasonType), nullable=False, default=FeedbackReasonType.NONE
    )
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    optional_edit: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    draft = relationship("ContentDraft")
    brief = relationship("ContentBrief")
