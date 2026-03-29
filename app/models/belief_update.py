from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import BeliefUpdateType
from app.db.base import Base


class BeliefUpdate(Base):
    """Append-only. Created only by the learning engine.
    No public create/update/delete endpoints.
    Read-only exposure through debug endpoints only.
    """

    __tablename__ = "belief_update"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(Integer, ForeignKey("business.id"), nullable=False)
    feedback_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("founder_feedback.id"), nullable=True)
    update_type: Mapped[BeliefUpdateType] = mapped_column(Enum(BeliefUpdateType), nullable=False)
    entity_changed: Mapped[str] = mapped_column(String, nullable=False)
    old_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    new_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    business = relationship("Business")
    feedback = relationship("FounderFeedback")
