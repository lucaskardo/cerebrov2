"""Debug service for CEREBRO v2.

Generates traceability reports explaining why an opportunity was chosen,
what entities influenced it, and what changed after feedback.
"""

from sqlalchemy.orm import Session

from app.models.belief_update import BeliefUpdate
from app.models.content_opportunity import ContentOpportunity
from app.models.founder_preference import FounderPreference
from app.models.pain_point import PainPoint
from app.models.product_claim import ProductClaim
from app.models.segment import Segment


def opportunity_debug_report(opportunity_id: int, db: Session) -> dict:
    """Generate full traceability report for an opportunity."""
    opp = db.get(ContentOpportunity, opportunity_id)
    if not opp:
        raise ValueError(f"Opportunity {opportunity_id} not found")

    segment = db.get(Segment, opp.target_segment_id)
    pain = db.get(PainPoint, opp.primary_pain_point_id)
    claim = db.get(ProductClaim, opp.product_hook_claim_id)

    preferences = (
        db.query(FounderPreference)
        .filter(FounderPreference.business_id == opp.business_id)
        .all()
    )

    recent_updates = (
        db.query(BeliefUpdate)
        .filter(BeliefUpdate.business_id == opp.business_id)
        .order_by(BeliefUpdate.created_at.desc())
        .limit(10)
        .all()
    )

    # Reconstruct score breakdown
    claim_conf = claim.confidence if claim else 0.0
    from app.services.opportunity_service import _compute_segment_relevance, _compute_goal_alignment
    from app.models.business import Business
    business = db.get(Business, opp.business_id)

    seg_rel = _compute_segment_relevance(opp.target_segment_id, db) if segment else 0.0
    goal_align = _compute_goal_alignment(opp.opportunity_type, business.goal if business else None)

    return {
        "opportunity_id": opp.id,
        "opportunity_type": opp.opportunity_type.value,
        "score": opp.score,
        "score_breakdown": {
            "claim_confidence_avg": round(claim_conf, 4),
            "segment_relevance": round(seg_rel, 4),
            "goal_alignment": round(goal_align, 4),
            "formula": (
                f"(0.5 × {claim_conf:.2f}) + (0.3 × {seg_rel:.2f}) + "
                f"(0.2 × {goal_align:.2f}) = {opp.score:.4f}"
            ),
        },
        "entities_used": {
            "segment": {"id": segment.id, "name": segment.name} if segment else None,
            "pain_points": [{"id": pain.id, "description": pain.description}] if pain else [],
            "claims": [
                {
                    "id": claim.id,
                    "text": claim.claim_text,
                    "status": claim.status.value,
                    "confidence": claim.confidence,
                }
            ] if claim else [],
            "preferences_applied": [
                {"id": p.id, "pref_type": p.pref_type.value, "value": p.value}
                for p in preferences
            ],
        },
        "changes_since_last_brief": [
            {
                "belief_update_id": u.id,
                "update_type": u.update_type.value,
                "reason": u.reason,
            }
            for u in recent_updates
        ],
    }
