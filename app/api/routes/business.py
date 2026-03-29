from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.business import Business
from app.schemas.business import BusinessCreate, BusinessRead

router = APIRouter(prefix="/businesses", tags=["businesses"])


@router.post("", response_model=BusinessRead, status_code=201)
def create_business(payload: BusinessCreate, db: Session = Depends(get_db)):
    record = Business(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[BusinessRead])
def list_businesses(db: Session = Depends(get_db)):
    return db.query(Business).all()


@router.get("/{id}", response_model=BusinessRead)
def get_business(id: int, db: Session = Depends(get_db)):
    record = db.get(Business, id)
    if not record:
        raise HTTPException(status_code=404, detail="Business not found")
    return record
