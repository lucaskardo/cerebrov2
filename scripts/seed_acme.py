"""Seed script for Acme Sleep Co — canonical test fixture.

Run with: python -m scripts.seed_acme
Idempotent: checks for existing business by name before inserting.
"""

from app.core.enums import (
    BeliefStatus,
    ClaimStatus,
    ClaimType,
    EvidenceType,
    PreferenceType,
)
from app.db.session import SessionLocal
from app.models.business import Business
from app.models.customer_language import CustomerLanguage
from app.models.evidence import Evidence
from app.models.founder_belief import FounderBelief
from app.models.founder_preference import FounderPreference
from app.models.pain_point import PainPoint
from app.models.product import Product
from app.models.product_claim import ProductClaim
from app.models.segment import Segment


def seed() -> None:
    db = SessionLocal()
    try:
        existing = db.query(Business).filter(Business.name == "Acme Sleep Co").first()
        if existing:
            print(f"Seed already exists: business id={existing.id}. Skipping.")
            return

        # Business
        biz = Business(
            name="Acme Sleep Co",
            description="DTC mattress brand for chronic back pain sufferers",
            goal="Increase online sales by 30% through content marketing",
            industry="DTC mattress / sleep wellness",
        )
        db.add(biz)
        db.flush()

        # Product
        product = Product(
            business_id=biz.id,
            name="BackRest Pro Mattress",
            description="Premium mattress designed for chronic back pain sufferers",
        )
        db.add(product)
        db.flush()

        # Product Claims
        claims_data = [
            ("Reduces back pain in 90% of users within 30 days", ClaimType.OUTCOME, ClaimStatus.ALLOWED, 0.85),
            ("Made with NASA-developed foam technology", ClaimType.SUPPORT, ClaimStatus.NEEDS_VALIDATION, 0.40),
            ("Cheapest premium mattress on the market", ClaimType.DIFFERENTIATION, ClaimStatus.FORBIDDEN, 0.0),
            ("Recommended by orthopedic specialists", ClaimType.SUPPORT, ClaimStatus.CAUTION, 0.60),
            ("Only mattress with adaptive lumbar zone", ClaimType.DIFFERENTIATION, ClaimStatus.ALLOWED, 0.75),
            ("Customers switch from competitors after one night", ClaimType.BUYING_TRIGGER, ClaimStatus.ALLOWED, 0.65),
        ]
        for text, ctype, status, conf in claims_data:
            db.add(ProductClaim(
                product_id=product.id,
                claim_text=text,
                claim_type=ctype,
                status=status,
                confidence=conf,
            ))

        # Segment
        seg = Segment(
            business_id=biz.id,
            name="Office workers with chronic back pain, ages 30-50",
            description="Desk workers who wake up stiff, have tried 2-3 mattresses that didn't help",
        )
        db.add(seg)
        db.flush()

        # Pain Points
        pain_points_data = [
            ("Wakes up with stiffness every morning", 8),
            ("Has tried 2-3 mattresses that didn't help", 7),
        ]
        for desc, intensity in pain_points_data:
            db.add(PainPoint(segment_id=seg.id, description=desc, intensity_score=intensity))

        # Customer Language
        phrases = [
            "I just want to wake up without pain",
            "I've tried everything",
            "My back is killing me by Friday",
        ]
        for phrase in phrases:
            db.add(CustomerLanguage(segment_id=seg.id, phrase=phrase))

        # Founder Preferences
        prefs_data = [
            (PreferenceType.TONE_BOUNDARY, "Empathetic but confident. Never sound like a used car salesman."),
            (PreferenceType.AVOID_PATTERN, "Never use 'revolutionary' or 'game-changer'"),
            (PreferenceType.STYLE_PREFERENCE, "Lead with the pain, then the solution. Not the other way around."),
        ]
        for ptype, value in prefs_data:
            db.add(FounderPreference(business_id=biz.id, pref_type=ptype, value=value))

        # Founder Beliefs
        beliefs_data = [
            ("Our mattress works because of the lumbar zone design, not the foam", BeliefStatus.VALIDATED),
            ("Most mattress content online is garbage because it's written by affiliates", BeliefStatus.UNVALIDATED),
        ]
        for text, status in beliefs_data:
            db.add(FounderBelief(business_id=biz.id, belief_text=text, status=status))

        # Evidence
        evidence_data = [
            (EvidenceType.CUSTOMER_DATA, "73% of customers mention back pain relief in reviews", "review_analysis_2024"),
            (EvidenceType.MARKET_OBSERVATION, "Competitor X claims 100% satisfaction but has 22% return rate", "competitor_returns_data"),
            (EvidenceType.OBJECTION, "Price is too high compared to Casper/Purple", "sales_call_notes"),
        ]
        for etype, content, source in evidence_data:
            db.add(Evidence(business_id=biz.id, evidence_type=etype, content=content, source_ref=source))

        db.commit()

        print(f"Seed complete: business id={biz.id}")
        print(f"  Product: {product.name} (id={product.id})")
        print(f"  Claims: 6")
        print(f"  Segment: {seg.name} (id={seg.id})")
        print(f"  Pain points: 2")
        print(f"  Customer language: 3")
        print(f"  Founder preferences: 3")
        print(f"  Founder beliefs: 2")
        print(f"  Evidence: 3")

    except Exception as e:
        db.rollback()
        print(f"Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
