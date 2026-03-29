from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.pain_point import PainPoint
from app.schemas.pain_point import PainPointCreate, PainPointRead

router = APIRouter(prefix="/pain-points", tags=["pain-points"])


@router.post("", response_model=PainPointRead, status_code=201)
def create_pain_point(payload: PainPointCreate, db: Session = Depends(get_db)):
    record = PainPoint(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[PainPointRead])
def list_pain_points(db: Session = Depends(get_db)):
    return db.query(PainPoint).all()


@router.get("/{id}", response_model=PainPointRead)
def get_pain_point(id: int, db: Session = Depends(get_db)):
    record = db.get(PainPoint, id)
    if not record:
        raise HTTPException(status_code=404, detail="PainPoint not found")
    return record
