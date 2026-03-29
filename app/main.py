from fastapi import FastAPI

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.api.routes import health
from app.api.routes import business, pain_point, product, product_claim, segment
from app.api.routes.founder import preference_router, belief_router, language_router
from app.api.routes.append_only import evidence_router, feedback_router
from app.api.routes.workflow import router as workflow_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

# Core entities
app.include_router(health.router)
app.include_router(business.router)
app.include_router(product.router)
app.include_router(segment.router)
app.include_router(pain_point.router)
app.include_router(product_claim.router)

# Founder domain
app.include_router(preference_router)
app.include_router(belief_router)
app.include_router(language_router)

# Append-only entities
app.include_router(evidence_router)
app.include_router(feedback_router)

# Core workflow (Gate 2)
app.include_router(workflow_router)
