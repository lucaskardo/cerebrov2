"""Opportunity engine for CEREBRO v2.

Generates up to 3 opportunities (one per type), scores and ranks them.
Deterministic. No LLM calls.

Score formula: (0.5 × claim_confidence_avg) + (0.3 × segment_relevance) + (0.2 × goal_alignment)
"""

from sqlalchemy.orm import Session

from app.core.enums import ClaimStatus, ClaimType, EvidenceType, OpportunityType
from app.models.business import Business
from app.models.content_opportunity import ContentOpportunity
from app.models.customer_language import CustomerLanguage
from app.models.evidence import Evidence
from app.models.pain_point import PainPoint
from app.models.product import Product
from app.models.product_claim import ProductClaim
from app.models.segment import Segment


def _compute_segment_relevance(segment_id: int, db: Session) -> float:
    """0.0-1.0 based on pain point and customer language density."""
    pain_count = db.query(PainPoint).filter(PainPoint.segment_id == segment_id).count()
    lang_count = db.query(CustomerLanguage).filter(CustomerLanguage.segment_id == segment_id).count()

    if pain_count >= 2 and lang_count >= 1:
        return 1.0
    if pain_count >= 1 and lang_count >= 1:
        return 0.7
    if pain_count >= 1:
        return 0.4
    return 0.1


def _compute_goal_alignment(opportunity_type: OpportunityType, goal: str | None) -> float:
    """Simple keyword match against business.goal."""
    if not goal:
        return 0.3

    goal_lower = goal.lower()

    if opportunity_type == OpportunityType.DIFFERENTIATION:
        if any(kw in goal_lower for kw in ("awareness", "brand", "visibility", "reach")):
            return 1.0
    elif opportunity_type == OpportunityType.OBJECTION:
        if any(kw in goal_lower for kw in ("conversion", "sales", "revenue", "close")):
            return 1.0
    elif opportunity_type == OpportunityType.FOUNDER_PRIORITY:
        return 0.8

    return 0.5


def _compute_score(claim_confidence_avg: float, segment_relevance: float, goal_alignment: float) -> float:
    return round((0.5 * claim_confidence_avg) + (0.3 * segment_relevance) + (0.2 * goal_alignment), 4)


def _get_top_pain_point(segment_id: int, db: Session) -> PainPoint | None:
    """Highest intensity_score, fallback to most recent."""
    return (
        db.query(PainPoint)
        .filter(PainPoint.segment_id == segment_id)
        .order_by(PainPoint.intensity_score.desc().nullslast(), PainPoint.created_at.desc())
        .first()
    )


def _try_differentiation(
    business: Business, product: Product, segment: Segment, db: Session
) -> ContentOpportunity | None:
    """Requires ≥1 differentiation claim with status allowed or caution."""
    claims = (
        db.query(ProductClaim)
        .filter(
            ProductClaim.product_id == product.id,
            ProductClaim.claim_type == ClaimType.DIFFERENTIATION,
            ProductClaim.status.in_([ClaimStatus.ALLOWED, ClaimStatus.CAUTION]),
        )
        .order_by(ProductClaim.confidence.desc().nullslast())
        .all()
    )
    if not claims:
        return None

    best_claim = claims[0]
    pain = _get_top_pain_point(segment.id, db)
    if not pain:
        return None

    conf_avg = sum(c.confidence or 0.0 for c in claims) / len(claims)
    seg_rel = _compute_segment_relevance(segment.id, db)
    goal_align = _compute_goal_alignment(OpportunityType.DIFFERENTIATION, business.goal)
    score = _compute_score(conf_avg, seg_rel, goal_align)

    return ContentOpportunity(
        business_id=business.id,
        title=f"Why {product.name} is different",
        angle=f"Your product does '{best_claim.claim_text}' differently. "
              f"Here's why that matters to customers who struggle with '{pain.description}'.",
        opportunity_type=OpportunityType.DIFFERENTIATION,
        target_segment_id=segment.id,
        primary_pain_point_id=pain.id,
        product_hook_claim_id=best_claim.id,
        business_goal_alignment=goal_align,
        confidence=0.50,
        why_this_opportunity=(
            f"Differentiation claim '{best_claim.claim_text}' has confidence {best_claim.confidence:.2f}. "
            f"Segment has relevance score {seg_rel:.1f}. Goal alignment: {goal_align:.1f}."
        ),
        score=score,
    )


def _try_objection(
    business: Business, product: Product, segment: Segment, db: Session
) -> ContentOpportunity | None:
    """Requires ≥1 evidence with type=objection."""
    objection = (
        db.query(Evidence)
        .filter(Evidence.business_id == business.id, Evidence.evidence_type == EvidenceType.OBJECTION)
        .order_by(Evidence.created_at.desc())
        .first()
    )
    if not objection:
        return None

    # Find the strongest counter-claim
    counter = (
        db.query(ProductClaim)
        .filter(
            ProductClaim.product_id == product.id,
            ProductClaim.status.in_([ClaimStatus.ALLOWED, ClaimStatus.CAUTION]),
        )
        .order_by(ProductClaim.confidence.desc().nullslast())
        .first()
    )
    if not counter:
        return None

    pain = _get_top_pain_point(segment.id, db)
    if not pain:
        return None

    conf_avg = counter.confidence or 0.5
    seg_rel = _compute_segment_relevance(segment.id, db)
    goal_align = _compute_goal_alignment(OpportunityType.OBJECTION, business.goal)
    score = _compute_score(conf_avg, seg_rel, goal_align)

    return ContentOpportunity(
        business_id=business.id,
        title=f"Addressing: {objection.content[:60]}",
        angle=f"Your customers hesitate because '{objection.content}'. "
              f"Address it using '{counter.claim_text}'.",
        opportunity_type=OpportunityType.OBJECTION,
        target_segment_id=segment.id,
        primary_pain_point_id=pain.id,
        product_hook_claim_id=counter.id,
        business_goal_alignment=goal_align,
        confidence=0.50,
        why_this_opportunity=(
            f"Objection '{objection.content[:50]}...' is a known barrier. "
            f"Counter-claim confidence: {counter.confidence:.2f}. "
            f"Goal alignment: {goal_align:.1f}."
        ),
        score=score,
    )


def _try_founder_priority(
    business: Business, product: Product, segment: Segment, db: Session
) -> ContentOpportunity | None:
    """Requires business.goal to be non-null."""
    if not business.goal:
        return None

    best_claim = (
        db.query(ProductClaim)
        .filter(
            ProductClaim.product_id == product.id,
            ProductClaim.status.in_([ClaimStatus.ALLOWED, ClaimStatus.CAUTION]),
        )
        .order_by(ProductClaim.confidence.desc().nullslast())
        .first()
    )
    if not best_claim:
        return None

    pain = _get_top_pain_point(segment.id, db)
    if not pain:
        return None

    conf_avg = best_claim.confidence or 0.5
    seg_rel = _compute_segment_relevance(segment.id, db)
    goal_align = _compute_goal_alignment(OpportunityType.FOUNDER_PRIORITY, business.goal)
    score = _compute_score(conf_avg, seg_rel, goal_align)

    return ContentOpportunity(
        business_id=business.id,
        title=f"Founder priority: {business.goal[:60]}",
        angle=f"To achieve '{business.goal}', the highest-confidence angle is "
              f"'{best_claim.claim_text}' targeting '{segment.name}'.",
        opportunity_type=OpportunityType.FOUNDER_PRIORITY,
        target_segment_id=segment.id,
        primary_pain_point_id=pain.id,
        product_hook_claim_id=best_claim.id,
        business_goal_alignment=goal_align,
        confidence=0.50,
        why_this_opportunity=(
            f"Business goal: '{business.goal}'. Best claim '{best_claim.claim_text}' "
            f"has confidence {best_claim.confidence:.2f}. Goal alignment: {goal_align:.1f}."
        ),
        score=score,
    )


def generate_opportunities(business_id: int, db: Session) -> list[ContentOpportunity]:
    """Generate up to 3 opportunities, one per type. Returns ranked by score descending."""
    business = db.get(Business, business_id)
    if not business:
        raise ValueError(f"Business {business_id} not found")

    product = db.query(Product).filter(Product.business_id == business_id).first()
    if not product:
        raise ValueError(f"No product found for business {business_id}")

    segment = db.query(Segment).filter(Segment.business_id == business_id).first()
    if not segment:
        raise ValueError(f"No segment found for business {business_id}")

    opportunities: list[ContentOpportunity] = []

    for builder in [_try_differentiation, _try_objection, _try_founder_priority]:
        opp = builder(business, product, segment, db)
        if opp:
            db.add(opp)
            opportunities.append(opp)

    if opportunities:
        db.commit()
        for opp in opportunities:
            db.refresh(opp)

    opportunities.sort(key=lambda o: o.score, reverse=True)
    return opportunities
