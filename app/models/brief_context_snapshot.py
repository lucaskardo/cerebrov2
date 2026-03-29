from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class BriefContextSnapshot(Base):
    """Append-only. No update/delete at router or service layer."""

    __tablename__ = "brief_context_snapshot"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    brief_id: Mapped[int] = mapped_column(Integer, ForeignKey("content_brief.id"), nullable=False)
    segment_id: Mapped[int] = mapped_column(Integer, nullable=False)
    pain_point_ids: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    claim_ids: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    preference_ids: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    customer_language_ids: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    evidence_ids: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    claim_confidences: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    opportunity_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    brief = relationship("ContentBrief")
