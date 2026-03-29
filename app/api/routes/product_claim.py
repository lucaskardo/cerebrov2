from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.product_claim import ProductClaim
from app.schemas.product_claim import ProductClaimCreate, ProductClaimRead

router = APIRouter(prefix="/product-claims", tags=["product-claims"])


@router.post("", response_model=ProductClaimRead, status_code=201)
def create_product_claim(payload: ProductClaimCreate, db: Session = Depends(get_db)):
    record = ProductClaim(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[ProductClaimRead])
def list_product_claims(db: Session = Depends(get_db)):
    return db.query(ProductClaim).all()


@router.get("/{id}", response_model=ProductClaimRead)
def get_product_claim(id: int, db: Session = Depends(get_db)):
    record = db.get(ProductClaim, id)
    if not record:
        raise HTTPException(status_code=404, detail="ProductClaim not found")
    return record
