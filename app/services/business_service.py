"""Business service — establishes the service layer pattern for CEREBRO.

Services contain business logic. Routes call services, not models directly.
This pattern will be followed by opportunity_service, brief_service,
feedback_service, learning_engine, and debug_service in Gate 2.
"""

from sqlalchemy.orm import Session

from app.models.business import Business
from app.schemas.business import BusinessCreate


def create_business(db: Session, payload: BusinessCreate) -> Business:
    record = Business(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_business(db: Session, business_id: int) -> Business | None:
    return db.get(Business, business_id)


def get_business_by_name(db: Session, name: str) -> Business | None:
    return db.query(Business).filter(Business.name == name).first()
