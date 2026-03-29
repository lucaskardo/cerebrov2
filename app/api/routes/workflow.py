"""Workflow routes for the CEREBRO core loop.

These are the Gate 2 endpoints that power:
opportunity generation → brief compilation → draft → feedback → learning
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.adapters.content_tool import generate_draft
from app.db.session import get_db
from app.models.content_brief import ContentBrief
from app.models.content_draft import ContentDraft
from app.models.brief_context_snapshot import BriefContextSnapshot
from app.schemas.content_brief import ContentBriefRead
from app.schemas.content_draft import ContentDraftRead
from app.schemas.content_opportunity import ContentOpportunityRead
from app.schemas.founder_feedback import FounderFeedbackCreate, FounderFeedbackRead
from app.schemas.belief_update import BeliefUpdateRead
from app.services.brief_service import compile_brief, compare_briefs
from app.services.debug_service import opportunity_debug_report
from app.services.feedback_service import submit_feedback
from app.services.opportunity_service import generate_opportunities

router = APIRouter(tags=["workflow"])


# --- Opportunities ---

@router.post("/businesses/{business_id}/generate-opportunities", response_model=list[ContentOpportunityRead])
def api_generate_opportunities(business_id: int, db: Session = Depends(get_db)):
    """Generate up to 3 ranked opportunities for a business."""
    try:
        opps = generate_opportunities(business_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return opps


# --- Brief ---

@router.post("/opportunities/{opportunity_id}/compile-brief", response_model=ContentBriefRead)
def api_compile_brief(opportunity_id: int, version: int = 1, db: Session = Depends(get_db)):
    """Compile a brief from an opportunity with context selection."""
    try:
        brief, _snapshot = compile_brief(opportunity_id, db, version=version)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return brief


# --- Draft ---

@router.post("/briefs/{brief_id}/generate-draft", response_model=ContentDraftRead)
def api_generate_draft(brief_id: int, db: Session = Depends(get_db)):
    """Generate a mock draft from a brief."""
    brief = db.get(ContentBrief, brief_id)
    if not brief:
        raise HTTPException(status_code=404, detail="Brief not found")

    draft_data = generate_draft(brief)
    draft = ContentDraft(brief_id=brief_id, **draft_data)
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft


# --- Feedback + Learning ---

@router.post("/feedback", response_model=FounderFeedbackRead)
def api_submit_feedback(payload: FounderFeedbackCreate, db: Session = Depends(get_db)):
    """Submit typed founder feedback. Triggers the learning engine automatically."""
    feedback, _updates = submit_feedback(db, payload)
    return feedback


@router.get("/feedback/{feedback_id}/belief-updates", response_model=list[BeliefUpdateRead])
def api_get_belief_updates_for_feedback(feedback_id: int, db: Session = Depends(get_db)):
    """Get all belief updates triggered by a specific feedback event."""
    from app.models.belief_update import BeliefUpdate
    updates = (
        db.query(BeliefUpdate)
        .filter(BeliefUpdate.feedback_id == feedback_id)
        .order_by(BeliefUpdate.created_at.asc())
        .all()
    )
    return updates


# --- Debug ---

@router.get("/opportunities/{opportunity_id}/debug")
def api_opportunity_debug(opportunity_id: int, db: Session = Depends(get_db)):
    """Full traceability report for an opportunity."""
    try:
        report = opportunity_debug_report(opportunity_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return report


# --- Compare briefs ---

@router.get("/briefs/compare")
def api_compare_briefs(brief_v1_id: int, brief_v2_id: int, db: Session = Depends(get_db)):
    """Compare two brief versions. The MVP1 acceptance test."""
    v1 = db.get(ContentBrief, brief_v1_id)
    v2 = db.get(ContentBrief, brief_v2_id)
    if not v1 or not v2:
        raise HTTPException(status_code=404, detail="Brief not found")

    snap_v1 = (
        db.query(BriefContextSnapshot)
        .filter(BriefContextSnapshot.brief_id == brief_v1_id)
        .first()
    )
    snap_v2 = (
        db.query(BriefContextSnapshot)
        .filter(BriefContextSnapshot.brief_id == brief_v2_id)
        .first()
    )
    if not snap_v1 or not snap_v2:
        raise HTTPException(status_code=404, detail="Snapshot not found")

    diff = compare_briefs(v1, v2, snap_v1, snap_v2)
    return diff
