from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import OpportunityType
from app.db.base import Base


class ContentOpportunity(Base):
    __tablename__ = "content_opportunity"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(Integer, ForeignKey("business.id"), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    angle: Mapped[str] = mapped_column(Text, nullable=False)
    opportunity_type: Mapped[OpportunityType] = mapped_column(Enum(OpportunityType), nullable=False)
    target_segment_id: Mapped[int] = mapped_column(Integer, ForeignKey("segment.id"), nullable=False)
    primary_pain_point_id: Mapped[int] = mapped_column(Integer, ForeignKey("pain_point.id"), nullable=False)
    product_hook_claim_id: Mapped[int] = mapped_column(Integer, ForeignKey("product_claim.id"), nullable=False)
    business_goal_alignment: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.50)
    why_this_opportunity: Mapped[str] = mapped_column(Text, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    business = relationship("Business")
    target_segment = relationship("Segment")
    primary_pain_point = relationship("PainPoint")
    product_hook_claim = relationship("ProductClaim")
