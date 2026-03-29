from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import BeliefStatus
from app.db.base import Base


class FounderBelief(Base):
    __tablename__ = "founder_belief"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(Integer, ForeignKey("business.id"), nullable=False)
    belief_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[BeliefStatus] = mapped_column(Enum(BeliefStatus), nullable=False, default=BeliefStatus.UNVALIDATED)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    business = relationship("Business")
