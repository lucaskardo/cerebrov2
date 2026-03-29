"""Feedback service for CEREBRO v2.

Captures typed founder feedback (append-only) and triggers the learning engine.
"""

from sqlalchemy.orm import Session

from app.models.brief_context_snapshot import BriefContextSnapshot
from app.models.founder_feedback import FounderFeedback
from app.schemas.founder_feedback import FounderFeedbackCreate
from app.services.learning_engine import apply_learning_rules


def submit_feedback(
    db: Session,
    payload: FounderFeedbackCreate,
) -> tuple[FounderFeedback, list]:
    """Store feedback (append-only) and run learning rules. Returns (feedback, belief_updates)."""
    feedback = FounderFeedback(**payload.model_dump())
    db.add(feedback)
    db.flush()

    # Find the snapshot for this brief to pass to the learning engine
    snapshot = (
        db.query(BriefContextSnapshot)
        .filter(BriefContextSnapshot.brief_id == payload.brief_id)
        .order_by(BriefContextSnapshot.created_at.desc())
        .first()
    )

    updates = apply_learning_rules(feedback, snapshot, db)

    db.commit()
    db.refresh(feedback)
    for u in updates:
        db.refresh(u)

    return feedback, updates
