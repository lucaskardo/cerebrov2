"""Learning engine for CEREBRO v2.

Pure deterministic rules. No LLM calls. No randomness.
Every call writes at least one belief_update record.

Confidence policy:
- Floor: 0.05, Ceiling: 0.95
- Max adjustment per event: ±0.25
- New opportunity default: 0.50
- New founder-stated claim default: 0.70
"""

import re

from sqlalchemy.orm import Session

from app.core.enums import (
    BeliefUpdateType,
    ClaimStatus,
    EvidenceType,
    FeedbackReasonType,
    FeedbackVerdict,
    PreferenceType,
)
from app.models.belief_update import BeliefUpdate
from app.models.brief_context_snapshot import BriefContextSnapshot
from app.models.content_opportunity import ContentOpportunity
from app.models.evidence import Evidence
from app.models.founder_feedback import FounderFeedback
from app.models.founder_preference import FounderPreference
from app.models.product_claim import ProductClaim


CONFIDENCE_FLOOR = 0.05
CONFIDENCE_CEILING = 0.95
MAX_ADJUSTMENT = 0.25

AVOIDANCE_MARKERS = ("don't", "dont", "stop", "never", "too ", "not ", "no more")
PREFERENCE_MARKERS = ("be more", "use a", "sound like", "prefer", "more ")


def _clamp_confidence(value: float) -> float:
    return max(CONFIDENCE_FLOOR, min(CONFIDENCE_CEILING, value))


def _adjust_confidence(current: float, delta: float) -> float:
    clamped_delta = max(-MAX_ADJUSTMENT, min(MAX_ADJUSTMENT, delta))
    return _clamp_confidence((current or 0.5) + clamped_delta)


def _parse_tone_clauses(comment: str) -> tuple[str | None, str | None]:
    """Parse a comment into tone_boundary and style_preference values.

    Split on commas, semicolons, and 'but'.
    Classify each clause by avoidance vs preference markers.
    Returns (tone_boundary_value, style_preference_value).
    """
    if not comment:
        return comment, None

    clauses = re.split(r"[,;]|\bbut\b", comment)
    clauses = [c.strip() for c in clauses if c.strip()]

    boundary_parts: list[str] = []
    style_parts: list[str] = []

    for clause in clauses:
        clause_lower = clause.lower()
        if any(marker in clause_lower for marker in AVOIDANCE_MARKERS):
            boundary_parts.append(clause)
        elif any(marker in clause_lower for marker in PREFERENCE_MARKERS):
            style_parts.append(clause)
        else:
            boundary_parts.append(clause)

    # Normalize: strip, lowercase, remove trailing periods
    def normalize(val: str) -> str:
        return val.strip().lower().rstrip(".")

    boundary_val = None
    style_val = None

    if boundary_parts:
        seen = set()
        deduped = []
        for p in boundary_parts:
            norm = normalize(p)
            if norm not in seen:
                seen.add(norm)
                deduped.append(p)
        boundary_val = "; ".join(deduped)

    if style_parts:
        seen = set()
        deduped = []
        for p in style_parts:
            norm = normalize(p)
            if norm not in seen:
                seen.add(norm)
                deduped.append(p)
        style_val = "; ".join(deduped)

    return boundary_val, style_val


def _create_update(
    db: Session,
    business_id: int,
    feedback_id: int | None,
    update_type: BeliefUpdateType,
    entity_changed: str,
    old_value: str | None,
    new_value: str | None,
    reason: str,
) -> BeliefUpdate:
    update = BeliefUpdate(
        business_id=business_id,
        feedback_id=feedback_id,
        update_type=update_type,
        entity_changed=entity_changed,
        old_value=old_value,
        new_value=new_value,
        reason=reason,
    )
    db.add(update)
    return update


def apply_learning_rules(
    feedback: FounderFeedback,
    snapshot: BriefContextSnapshot | None,
    db: Session,
) -> list[BeliefUpdate]:
    """Apply deterministic learning rules. Returns list of belief_updates created."""
    updates: list[BeliefUpdate] = []

    # Resolve business_id from the opportunity chain
    from app.models.content_brief import ContentBrief
    brief = db.get(ContentBrief, feedback.brief_id)
    if not brief:
        return updates

    from app.models.content_opportunity import ContentOpportunity
    opp = db.get(ContentOpportunity, brief.opportunity_id)
    if not opp:
        return updates

    business_id = opp.business_id

    # --- REJECT rules ---
    if feedback.verdict == FeedbackVerdict.REJECT:

        # L1: generic
        if feedback.reason_type == FeedbackReasonType.GENERIC:
            old_conf = opp.confidence
            opp.confidence = _adjust_confidence(old_conf, -0.15)
            updates.append(_create_update(
                db, business_id, feedback.id,
                BeliefUpdateType.CONFIDENCE_CHANGE,
                f"content_opportunity:{opp.id}",
                str(old_conf), str(opp.confidence),
                "Rejected as generic — context selection likely missed the mark",
            ))

        # L2: wrong_audience
        elif feedback.reason_type == FeedbackReasonType.WRONG_AUDIENCE:
            old_conf = opp.confidence
            opp.confidence = _adjust_confidence(old_conf, -0.10)
            updates.append(_create_update(
                db, business_id, feedback.id,
                BeliefUpdateType.CONFIDENCE_CHANGE,
                f"content_opportunity:{opp.id}",
                str(old_conf), str(opp.confidence),
                f"Wrong audience — segment {opp.target_segment_id} mismatch for this angle",
            ))

        # L3: wrong_tone (expanded with clause parsing)
        elif feedback.reason_type == FeedbackReasonType.WRONG_TONE:
            boundary_val, style_val = _parse_tone_clauses(feedback.comment)

            if boundary_val:
                # Check for conflict with existing tone_boundary
                existing = (
                    db.query(FounderPreference)
                    .filter(
                        FounderPreference.business_id == business_id,
                        FounderPreference.pref_type == PreferenceType.TONE_BOUNDARY,
                    )
                    .first()
                )
                if existing and existing.value.lower().strip() != boundary_val.lower().strip():
                    # Conflict — log it, don't overwrite
                    db.add(Evidence(
                        business_id=business_id,
                        evidence_type=EvidenceType.FOUNDER_STATEMENT,
                        content=f"Conflicting tone boundary: was '{existing.value}', now '{boundary_val}'",
                        source_ref=f"feedback:{feedback.id}",
                    ))
                    updates.append(_create_update(
                        db, business_id, feedback.id,
                        BeliefUpdateType.CONFLICT_FLAGGED,
                        f"founder_preference:{existing.id}",
                        existing.value, boundary_val,
                        "New tone boundary conflicts with existing preference",
                    ))
                elif existing:
                    old_val = existing.value
                    existing.value = boundary_val
                    updates.append(_create_update(
                        db, business_id, feedback.id,
                        BeliefUpdateType.PREFERENCE_UPDATED,
                        f"founder_preference:{existing.id}",
                        old_val, boundary_val,
                        "Tone boundary updated from wrong_tone feedback",
                    ))
                else:
                    pref = FounderPreference(
                        business_id=business_id,
                        pref_type=PreferenceType.TONE_BOUNDARY,
                        value=boundary_val,
                    )
                    db.add(pref)
                    db.flush()
                    updates.append(_create_update(
                        db, business_id, feedback.id,
                        BeliefUpdateType.PREFERENCE_CREATED,
                        f"founder_preference:{pref.id}",
                        None, boundary_val,
                        "Tone boundary created from wrong_tone feedback",
                    ))

            if style_val:
                existing_style = (
                    db.query(FounderPreference)
                    .filter(
                        FounderPreference.business_id == business_id,
                        FounderPreference.pref_type == PreferenceType.STYLE_PREFERENCE,
                    )
                    .first()
                )
                if existing_style:
                    old_val = existing_style.value
                    existing_style.value = style_val
                    updates.append(_create_update(
                        db, business_id, feedback.id,
                        BeliefUpdateType.PREFERENCE_UPDATED,
                        f"founder_preference:{existing_style.id}",
                        old_val, style_val,
                        "Style preference updated from wrong_tone feedback",
                    ))
                else:
                    pref = FounderPreference(
                        business_id=business_id,
                        pref_type=PreferenceType.STYLE_PREFERENCE,
                        value=style_val,
                    )
                    db.add(pref)
                    db.flush()
                    updates.append(_create_update(
                        db, business_id, feedback.id,
                        BeliefUpdateType.PREFERENCE_CREATED,
                        f"founder_preference:{pref.id}",
                        None, style_val,
                        "Style preference created from wrong_tone feedback",
                    ))

            # If no clauses parsed at all, still create a default tone_boundary
            if not boundary_val and not style_val and feedback.comment:
                pref = FounderPreference(
                    business_id=business_id,
                    pref_type=PreferenceType.TONE_BOUNDARY,
                    value=feedback.comment,
                )
                db.add(pref)
                db.flush()
                updates.append(_create_update(
                    db, business_id, feedback.id,
                    BeliefUpdateType.PREFERENCE_CREATED,
                    f"founder_preference:{pref.id}",
                    None, feedback.comment,
                    "Tone boundary created from wrong_tone feedback (unparsed comment)",
                ))

        # L4: weak_argument
        elif feedback.reason_type == FeedbackReasonType.WEAK_ARGUMENT:
            hook_claim = db.get(ProductClaim, opp.product_hook_claim_id)
            if hook_claim:
                old_conf = hook_claim.confidence
                hook_claim.confidence = _adjust_confidence(old_conf or 0.5, -0.10)
                updates.append(_create_update(
                    db, business_id, feedback.id,
                    BeliefUpdateType.CONFIDENCE_CHANGE,
                    f"product_claim:{hook_claim.id}",
                    str(old_conf), str(hook_claim.confidence),
                    f"Weak argument — claim '{hook_claim.claim_text[:40]}' needs stronger evidence",
                ))

        # L5: incorrect_claim
        elif feedback.reason_type == FeedbackReasonType.INCORRECT_CLAIM:
            hook_claim = db.get(ProductClaim, opp.product_hook_claim_id)
            if hook_claim:
                old_status = hook_claim.status
                old_conf = hook_claim.confidence
                hook_claim.status = ClaimStatus.NEEDS_VALIDATION
                hook_claim.confidence = _adjust_confidence(old_conf or 0.5, -0.25)
                updates.append(_create_update(
                    db, business_id, feedback.id,
                    BeliefUpdateType.CLAIM_STATUS_CHANGE,
                    f"product_claim:{hook_claim.id}",
                    f"status={old_status.value}, conf={old_conf}",
                    f"status=needs_validation, conf={hook_claim.confidence}",
                    f"Claim marked needs_validation — founder says it's incorrect",
                ))

        # L6: not_commercial
        elif feedback.reason_type == FeedbackReasonType.NOT_COMMERCIAL:
            old_conf = opp.confidence
            opp.confidence = _adjust_confidence(old_conf, -0.10)
            updates.append(_create_update(
                db, business_id, feedback.id,
                BeliefUpdateType.CONFIDENCE_CHANGE,
                f"content_opportunity:{opp.id}",
                str(old_conf), str(opp.confidence),
                "Not commercial enough — opportunity doesn't serve business goal",
            ))

    # --- REVISE rules ---
    elif feedback.verdict == FeedbackVerdict.REVISE:
        # L7: store edit as evidence
        if feedback.optional_edit:
            evidence = Evidence(
                business_id=business_id,
                evidence_type=EvidenceType.FOUNDER_EDIT,
                content=feedback.optional_edit,
                source_ref=f"feedback:{feedback.id}",
            )
            db.add(evidence)
            db.flush()
            updates.append(_create_update(
                db, business_id, feedback.id,
                BeliefUpdateType.PATTERN_CAPTURED,
                f"evidence:{evidence.id}",
                None, feedback.optional_edit[:100],
                "Founder edit captured as evidence for future briefs",
            ))
        else:
            updates.append(_create_update(
                db, business_id, feedback.id,
                BeliefUpdateType.PATTERN_CAPTURED,
                f"content_brief:{feedback.brief_id}",
                None, feedback.comment,
                "Revision requested without edit — comment noted",
            ))

    # --- APPROVE rules ---
    elif feedback.verdict == FeedbackVerdict.APPROVE:
        # L8: reinforce
        old_conf = opp.confidence
        opp.confidence = _adjust_confidence(old_conf, +0.05)
        updates.append(_create_update(
            db, business_id, feedback.id,
            BeliefUpdateType.CONFIDENCE_CHANGE,
            f"content_opportunity:{opp.id}",
            str(old_conf), str(opp.confidence),
            f"Approved — reinforcing angle '{opp.title[:40]}' with current context pattern",
        ))

    return updates
