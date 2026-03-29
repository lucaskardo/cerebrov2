from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.segment import Segment
from app.schemas.segment import SegmentCreate, SegmentRead

router = APIRouter(prefix="/segments", tags=["segments"])


@router.post("", response_model=SegmentRead, status_code=201)
def create_segment(payload: SegmentCreate, db: Session = Depends(get_db)):
    record = Segment(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[SegmentRead])
def list_segments(db: Session = Depends(get_db)):
    return db.query(Segment).all()


@router.get("/{id}", response_model=SegmentRead)
def get_segment(id: int, db: Session = Depends(get_db)):
    record = db.get(Segment, id)
    if not record:
        raise HTTPException(status_code=404, detail="Segment not found")
    return record
