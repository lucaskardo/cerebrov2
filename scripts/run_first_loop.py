"""First-loop acceptance test for CEREBRO v2.

Runs the full contract:
1. Seed → 2. Generate opportunities → 3. Compile brief V1 → 4. Mock draft V1
→ 5. Submit wrong_tone feedback → 6. Learning engine runs
→ 7. Compile brief V2 → 8. Compare V1 vs V2 → 9. Assert change

Run with: python -m scripts.run_first_loop
Requires: database running, seed_acme.py already executed
"""

import json
import sys

from app.core.enums import FeedbackReasonType, FeedbackVerdict
from app.db.session import SessionLocal
from app.models.business import Business
from app.models.content_brief import ContentBrief
from app.models.content_draft import ContentDraft
from app.models.founder_feedback import FounderFeedback
from app.adapters.content_tool import generate_draft
from app.services.brief_service import compile_brief, compare_briefs
from app.services.feedback_service import submit_feedback
from app.services.opportunity_service import generate_opportunities
from app.schemas.founder_feedback import FounderFeedbackCreate
from app.models.brief_context_snapshot import BriefContextSnapshot


def run() -> None:
    db = SessionLocal()
    try:
        # Step 1: Verify seed exists
        biz = db.query(Business).filter(Business.name == "Acme Sleep Co").first()
        if not biz:
            print("ERROR: Run seed_acme.py first")
            sys.exit(1)
        print(f"Step 1: Seed verified — business id={biz.id}")

        # Step 2: Generate opportunities
        opps = generate_opportunities(biz.id, db)
        print(f"Step 2: Generated {len(opps)} opportunities:")
        for opp in opps:
            print(f"  [{opp.opportunity_type.value}] {opp.title} (score={opp.score:.4f})")

        if not opps:
            print("ERROR: No opportunities generated")
            sys.exit(1)

        top_opp = opps[0]
        print(f"\nSelected top opportunity: id={top_opp.id}, type={top_opp.opportunity_type.value}")

        # Step 3: Compile brief V1
        brief_v1, snapshot_v1 = compile_brief(top_opp.id, db, version=1)
        print(f"\nStep 3: Brief V1 compiled (id={brief_v1.id}, version={brief_v1.version})")
        print(f"  Tone guidance: {brief_v1.tone_guidance}")
        print(f"  Avoid patterns: {brief_v1.avoid_patterns}")
        print(f"  Allowed claims: {len(brief_v1.allowed_claims)}")

        # Step 4: Generate mock draft V1
        draft_data = generate_draft(brief_v1)
        draft_v1 = ContentDraft(brief_id=brief_v1.id, **draft_data)
        db.add(draft_v1)
        db.commit()
        db.refresh(draft_v1)
        print(f"\nStep 4: Mock draft V1 generated (id={draft_v1.id})")

        # Step 5: Submit wrong_tone feedback
        feedback_payload = FounderFeedbackCreate(
            draft_id=draft_v1.id,
            brief_id=brief_v1.id,
            verdict=FeedbackVerdict.REJECT,
            reason_type=FeedbackReasonType.WRONG_TONE,
            comment="too salesy, but be more empathetic",
        )
        feedback, updates = submit_feedback(db, feedback_payload)
        print(f"\nStep 5-6: Feedback submitted (id={feedback.id}), {len(updates)} belief updates:")
        for u in updates:
            print(f"  [{u.update_type.value}] {u.entity_changed}: {u.reason}")

        # Step 7: Compile brief V2
        brief_v2, snapshot_v2 = compile_brief(top_opp.id, db, version=2)
        print(f"\nStep 7: Brief V2 compiled (id={brief_v2.id}, version={brief_v2.version})")
        print(f"  Tone guidance: {brief_v2.tone_guidance}")
        print(f"  Avoid patterns: {brief_v2.avoid_patterns}")

        # Step 8: Compare
        diff = compare_briefs(brief_v1, brief_v2, snapshot_v1, snapshot_v2)
        print(f"\nStep 8: Comparison result:")
        print(json.dumps(diff, indent=2, default=str))

        # Step 9: Assert
        tone_changed = diff.get("tone_changed", False)
        patterns_grew = len(diff.get("new_avoid_patterns", [])) > 0
        passed = tone_changed or patterns_grew

        print(f"\n{'='*60}")
        if passed:
            print("ACCEPTANCE TEST PASSED")
            print(f"  tone_changed={tone_changed}, new_avoid_patterns={diff.get('new_avoid_patterns', [])}")
        else:
            print("ACCEPTANCE TEST FAILED")
            print("  Neither tone_guidance changed nor avoid_patterns grew after wrong_tone rejection.")
            print("  The learning engine may have a bug.")
        print(f"{'='*60}")

        # Step 10: Generate mock draft V2
        draft_data_v2 = generate_draft(brief_v2)
        draft_v2 = ContentDraft(brief_id=brief_v2.id, **draft_data_v2)
        db.add(draft_v2)
        db.commit()
        db.refresh(draft_v2)
        print(f"\nStep 10: Mock draft V2 generated (id={draft_v2.id})")
        print("\nDraft V2 body preview:")
        print(draft_v2.body[:500])

    except Exception as e:
        db.rollback()
        print(f"ERROR: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run()
