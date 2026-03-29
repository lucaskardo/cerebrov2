from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ContentBrief(Base):
    __tablename__ = "content_brief"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    opportunity_id: Mapped[int] = mapped_column(Integer, ForeignKey("content_opportunity.id"), nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    target_segment: Mapped[str] = mapped_column(Text, nullable=False)
    primary_pain: Mapped[str] = mapped_column(Text, nullable=False)
    product_hook: Mapped[str] = mapped_column(Text, nullable=False)
    allowed_claims: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    excluded_claims: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    tone_guidance: Mapped[str | None] = mapped_column(Text, nullable=True)
    avoid_patterns: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    customer_voice: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    known: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    assumed: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    unknown: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    opportunity = relationship("ContentOpportunity")
