"""Append-only entity routes. POST + GET only. No PUT, PATCH, or DELETE."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.evidence import Evidence
from app.models.founder_feedback import FounderFeedback
from app.schemas.evidence import EvidenceCreate, EvidenceRead
from app.schemas.founder_feedback import FounderFeedbackCreate, FounderFeedbackRead

evidence_router = APIRouter(prefix="/evidence", tags=["evidence"])
feedback_router = APIRouter(prefix="/founder-feedback", tags=["founder-feedback"])


# --- Evidence (append-only) ---

@evidence_router.post("", response_model=EvidenceRead, status_code=201)
def create_evidence(payload: EvidenceCreate, db: Session = Depends(get_db)):
    record = Evidence(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@evidence_router.get("/{id}", response_model=EvidenceRead)
def get_evidence(id: int, db: Session = Depends(get_db)):
    record = db.get(Evidence, id)
    if not record:
        raise HTTPException(status_code=404, detail="Evidence not found")
    return record


# --- Founder Feedback (append-only) ---

@feedback_router.post("", response_model=FounderFeedbackRead, status_code=201)
def create_founder_feedback(payload: FounderFeedbackCreate, db: Session = Depends(get_db)):
    record = FounderFeedback(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@feedback_router.get("/{id}", response_model=FounderFeedbackRead)
def get_founder_feedback(id: int, db: Session = Depends(get_db)):
    record = db.get(FounderFeedback, id)
    if not record:
        raise HTTPException(status_code=404, detail="FounderFeedback not found")
    return record
