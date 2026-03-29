"""Brief compiler for CEREBRO v2.

Selects context, builds the brief, creates an immutable snapshot,
classifies claims into known/assumed/unknown, and supports V1 vs V2 comparison.
"""

from sqlalchemy.orm import Session

from app.core.enums import ClaimStatus, PreferenceType
from app.models.brief_context_snapshot import BriefContextSnapshot
from app.models.content_brief import ContentBrief
from app.models.content_opportunity import ContentOpportunity
from app.models.customer_language import CustomerLanguage
from app.models.evidence import Evidence
from app.models.founder_preference import FounderPreference
from app.models.pain_point import PainPoint
from app.models.product_claim import ProductClaim
from app.models.segment import Segment


def _select_pain_points(segment_id: int, db: Session, limit: int = 2) -> list[PainPoint]:
    """Top pain points by intensity_score descending, then most recent."""
    return (
        db.query(PainPoint)
        .filter(PainPoint.segment_id == segment_id)
        .order_by(PainPoint.intensity_score.desc().nullslast(), PainPoint.created_at.desc())
        .limit(limit)
        .all()
    )


def _select_claims(product_id: int, hook_claim_id: int, db: Session, limit: int = 2) -> list[ProductClaim]:
    """Hook claim first, then highest confidence allowed/caution claims."""
    hook = db.get(ProductClaim, hook_claim_id)
    claims = [hook] if hook else []

    others = (
        db.query(ProductClaim)
        .filter(
            ProductClaim.product_id == product_id,
            ProductClaim.id != hook_claim_id,
            ProductClaim.status.in_([ClaimStatus.ALLOWED, ClaimStatus.CAUTION]),
        )
        .order_by(ProductClaim.confidence.desc().nullslast())
        .limit(limit - len(claims))
        .all()
    )
    claims.extend(others)
    return claims


def _get_excluded_claims(product_id: int, db: Session) -> list[ProductClaim]:
    """Claims with status forbidden."""
    return (
        db.query(ProductClaim)
        .filter(ProductClaim.product_id == product_id, ProductClaim.status == ClaimStatus.FORBIDDEN)
        .all()
    )


def _select_evidence(business_id: int, db: Session, limit: int = 3) -> list[Evidence]:
    """Most recent evidence entries."""
    return (
        db.query(Evidence)
        .filter(Evidence.business_id == business_id)
        .order_by(Evidence.created_at.desc())
        .limit(limit)
        .all()
    )


def _classify_known_assumed_unknown(
    claims: list[ProductClaim],
    evidence_list: list[Evidence],
    segment_id: int,
    db: Session,
) -> tuple[list[str], list[str], list[str]]:
    """Classify into known, assumed, unknown."""
    evidence_claim_texts = {e.content.lower() for e in evidence_list}
    lang_count = db.query(CustomerLanguage).filter(CustomerLanguage.segment_id == segment_id).count()

    known: list[str] = []
    assumed: list[str] = []
    unknown: list[str] = []

    for claim in claims:
        has_evidence = any(
            claim.claim_text.lower()[:30] in e_text or e_text[:30] in claim.claim_text.lower()
            for e_text in evidence_claim_texts
        )
        conf = claim.confidence or 0.0

        if claim.status == ClaimStatus.ALLOWED and conf >= 0.70 and has_evidence:
            known.append(claim.claim_text)
        elif claim.status == ClaimStatus.CAUTION:
            assumed.append(f"{claim.claim_text} (caution)")
        elif claim.status == ClaimStatus.ALLOWED and conf < 0.70:
            assumed.append(claim.claim_text)
        else:
            assumed.append(claim.claim_text)

    # Evidence-backed facts that aren't claims
    for ev in evidence_list:
        if not any(ev.content.lower()[:30] in k.lower() for k in known):
            known.append(f"[evidence] {ev.content}")

    # Unknown gaps
    if lang_count == 0:
        unknown.append("No customer language recorded for this segment")

    for claim in claims:
        claim_evidence = [e for e in evidence_list if claim.claim_text.lower()[:20] in e.content.lower()]
        if not claim_evidence and claim.status == ClaimStatus.ALLOWED:
            unknown.append(f"No evidence supporting: {claim.claim_text}")

    return known, assumed, unknown


def compile_brief(
    opportunity_id: int,
    db: Session,
    version: int = 1,
) -> tuple[ContentBrief, BriefContextSnapshot]:
    """Compile a brief from an opportunity with context selection. Returns (brief, snapshot)."""
    opp = db.get(ContentOpportunity, opportunity_id)
    if not opp:
        raise ValueError(f"Opportunity {opportunity_id} not found")

    segment = db.get(Segment, opp.target_segment_id)
    pain_points = _select_pain_points(opp.target_segment_id, db)
    claims = _select_claims(opp.product_hook_claim_id, opp.product_hook_claim_id, db)
    excluded = _get_excluded_claims(opp.product_hook_claim_id, db)
    evidence_list = _select_evidence(opp.business_id, db)

    preferences = (
        db.query(FounderPreference)
        .filter(FounderPreference.business_id == opp.business_id)
        .all()
    )
    customer_langs = (
        db.query(CustomerLanguage)
        .filter(CustomerLanguage.segment_id == opp.target_segment_id)
        .all()
    )

    # Build tone guidance from preferences
    tone_parts = [p.value for p in preferences if p.pref_type == PreferenceType.TONE_BOUNDARY]
    style_parts = [p.value for p in preferences if p.pref_type == PreferenceType.STYLE_PREFERENCE]
    tone_guidance = "; ".join(tone_parts + style_parts) if (tone_parts or style_parts) else None

    avoid_patterns = [p.value for p in preferences if p.pref_type == PreferenceType.AVOID_PATTERN]

    known, assumed, unknown = _classify_known_assumed_unknown(
        claims, evidence_list, opp.target_segment_id, db
    )

    hook_claim = db.get(ProductClaim, opp.product_hook_claim_id)
    primary_pain = pain_points[0] if pain_points else None

    brief = ContentBrief(
        opportunity_id=opportunity_id,
        objective=opp.angle,
        target_segment=f"{segment.name}: {segment.description}" if segment else "Unknown",
        primary_pain=primary_pain.description if primary_pain else "Unknown",
        product_hook=hook_claim.claim_text if hook_claim else "Unknown",
        allowed_claims=[c.claim_text for c in claims if c.status in (ClaimStatus.ALLOWED, ClaimStatus.CAUTION)],
        excluded_claims=[c.claim_text for c in excluded],
        tone_guidance=tone_guidance,
        avoid_patterns=avoid_patterns,
        customer_voice=[cl.phrase for cl in customer_langs],
        known=known,
        assumed=assumed,
        unknown=unknown,
        version=version,
    )
    db.add(brief)
    db.flush()

    snapshot = BriefContextSnapshot(
        brief_id=brief.id,
        segment_id=opp.target_segment_id,
        pain_point_ids=[p.id for p in pain_points],
        claim_ids=[c.id for c in claims],
        preference_ids=[p.id for p in preferences],
        customer_language_ids=[cl.id for cl in customer_langs],
        evidence_ids=[e.id for e in evidence_list],
        claim_confidences={str(c.id): c.confidence or 0.0 for c in claims},
        opportunity_confidence=opp.confidence,
    )
    db.add(snapshot)
    db.commit()
    db.refresh(brief)
    db.refresh(snapshot)

    return brief, snapshot


def compare_briefs(
    v1: ContentBrief,
    v2: ContentBrief,
    snapshot_v1: BriefContextSnapshot,
    snapshot_v2: BriefContextSnapshot,
) -> dict:
    """Compare two brief versions. Returns a diff dict for the acceptance test."""
    return {
        "tone_changed": v1.tone_guidance != v2.tone_guidance,
        "claims_added": list(set(v2.allowed_claims) - set(v1.allowed_claims)),
        "claims_removed": list(set(v1.allowed_claims) - set(v2.allowed_claims)),
        "exclusions_added": list(set(v2.excluded_claims) - set(v1.excluded_claims)),
        "known_to_assumed": list(set(v1.known) & set(v2.assumed)),
        "new_avoid_patterns": list(set(v2.avoid_patterns) - set(v1.avoid_patterns)),
        "customer_voice_added": list(set(v2.customer_voice) - set(v1.customer_voice)),
        "confidence_v1": snapshot_v1.opportunity_confidence,
        "confidence_v2": snapshot_v2.opportunity_confidence,
        "version_v1": v1.version,
        "version_v2": v2.version,
    }
