from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.founder_preference import FounderPreference
from app.models.founder_belief import FounderBelief
from app.models.customer_language import CustomerLanguage
from app.schemas.founder_preference import FounderPreferenceCreate, FounderPreferenceRead
from app.schemas.founder_belief import FounderBeliefCreate, FounderBeliefRead
from app.schemas.customer_language import CustomerLanguageCreate, CustomerLanguageRead

preference_router = APIRouter(prefix="/founder-preferences", tags=["founder-preferences"])
belief_router = APIRouter(prefix="/founder-beliefs", tags=["founder-beliefs"])
language_router = APIRouter(prefix="/customer-language", tags=["customer-language"])


# --- Founder Preferences ---

@preference_router.post("", response_model=FounderPreferenceRead, status_code=201)
def create_founder_preference(payload: FounderPreferenceCreate, db: Session = Depends(get_db)):
    record = FounderPreference(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@preference_router.get("/{id}", response_model=FounderPreferenceRead)
def get_founder_preference(id: int, db: Session = Depends(get_db)):
    record = db.get(FounderPreference, id)
    if not record:
        raise HTTPException(status_code=404, detail="FounderPreference not found")
    return record


# --- Founder Beliefs ---

@belief_router.post("", response_model=FounderBeliefRead, status_code=201)
def create_founder_belief(payload: FounderBeliefCreate, db: Session = Depends(get_db)):
    record = FounderBelief(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@belief_router.get("/{id}", response_model=FounderBeliefRead)
def get_founder_belief(id: int, db: Session = Depends(get_db)):
    record = db.get(FounderBelief, id)
    if not record:
        raise HTTPException(status_code=404, detail="FounderBelief not found")
    return record


# --- Customer Language ---

@language_router.post("", response_model=CustomerLanguageRead, status_code=201)
def create_customer_language(payload: CustomerLanguageCreate, db: Session = Depends(get_db)):
    record = CustomerLanguage(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@language_router.get("/{id}", response_model=CustomerLanguageRead)
def get_customer_language(id: int, db: Session = Depends(get_db)):
    record = db.get(CustomerLanguage, id)
    if not record:
        raise HTTPException(status_code=404, detail="CustomerLanguage not found")
    return record
