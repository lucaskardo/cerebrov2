from fastapi import FastAPI

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.api.routes import health
from app.api.routes import business, pain_point, product, product_claim, segment

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.include_router(health.router)
app.include_router(business.router)
app.include_router(product.router)
app.include_router(segment.router)
app.include_router(pain_point.router)
app.include_router(product_claim.router)
