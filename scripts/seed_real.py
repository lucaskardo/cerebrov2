"""Seed script for Ergonomica Office — real business onboarding.

Run with: python -m scripts.seed_real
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
        existing = db.query(Business).filter(Business.name == "Ergonomica Office").first()
        if existing:
            print(f"Seed already exists: business id={existing.id}. Skipping.")
            return

        # Business
        biz = Business(
            name="Ergonomica Office",
            description=(
                "Brand and store of quality ergonomic office furniture. "
                "Product catalog: standing desks, ergonomic chairs, monitor arms, "
                "meeting tables, workstations, cabinets, laptop supports, executive desks, lounge seating."
            ),
            goal="Drive content traffic that converts across all product categories",
            industry="Ergonomic office furniture / workspace solutions",
        )
        db.add(biz)
        db.flush()

        # Flagship product — ergonomic chairs (key revenue + differentiator)
        chairs = Product(
            business_id=biz.id,
            name="Ergonomic Chair Collection",
            description=(
                "Curated selection of ergonomic chairs for home offices, corporate, and government. "
                "Includes lumbar support, adjustable armrests, and breathable mesh options."
            ),
        )
        db.add(chairs)
        db.flush()

        # Product Claims — chairs
        chair_claims = [
            ("5-year warranty on all chairs", ClaimType.DIFFERENTIATION, ClaimStatus.ALLOWED, 0.90),
            ("Delivery and assembly included — we set it up for you", ClaimType.DIFFERENTIATION, ClaimStatus.ALLOWED, 0.85),
            ("We match the chair to your body and work style, not just your budget", ClaimType.DIFFERENTIATION, ClaimStatus.ALLOWED, 0.80),
            ("Reduces back pain and fatigue from long work sessions", ClaimType.OUTCOME, ClaimStatus.ALLOWED, 0.75),
            ("Higher quality than big-box alternatives at a comparable price point", ClaimType.DIFFERENTIATION, ClaimStatus.CAUTION, 0.60),
            ("Our sales team listens first and recommends second — no pressure", ClaimType.BUYING_TRIGGER, ClaimStatus.ALLOWED, 0.70),
        ]
        for text, ctype, status, conf in chair_claims:
            db.add(ProductClaim(
                product_id=chairs.id,
                claim_text=text,
                claim_type=ctype,
                status=status,
                confidence=conf,
            ))

        # Office remodeling as second product
        remodel = Product(
            business_id=biz.id,
            name="Office Remodeling Solutions",
            description=(
                "Full office fit-out service for companies and interior designers. "
                "Covers workstations, meeting tables, executive desks, lounge seating, and storage."
            ),
        )
        db.add(remodel)
        db.flush()

        remodel_claims = [
            ("End-to-end project support from selection to assembly", ClaimType.DIFFERENTIATION, ClaimStatus.ALLOWED, 0.85),
            ("Design-oriented catalog — functional furniture that looks the part", ClaimType.DIFFERENTIATION, ClaimStatus.ALLOWED, 0.80),
            ("We work within your budget to maximize quality per seat", ClaimType.BUYING_TRIGGER, ClaimStatus.ALLOWED, 0.70),
            ("Trusted by interior designers and government procurement teams", ClaimType.SUPPORT, ClaimStatus.NEEDS_VALIDATION, 0.50),
        ]
        for text, ctype, status, conf in remodel_claims:
            db.add(ProductClaim(
                product_id=remodel.id,
                claim_text=text,
                claim_type=ctype,
                status=status,
                confidence=conf,
            ))

        # Segments
        seg_backpain = Segment(
            business_id=biz.id,
            name="Back-pain sufferers seeking ergonomic chairs",
            description=(
                "Individuals spending 6-10 hours/day seated, experiencing chronic back or neck pain. "
                "Have often tried cheap chairs that didn't help. Motivated by health, not aesthetics."
            ),
        )
        db.add(seg_backpain)
        db.flush()

        pain_points_backpain = [
            ("Can't find a quality ergonomic chair at a price that feels justified", 9),
            ("Bought chairs before that broke or gave no real support", 8),
            ("Doesn't know which ergonomic features actually matter for their pain", 7),
        ]
        for desc, intensity in pain_points_backpain:
            db.add(PainPoint(segment_id=seg_backpain.id, description=desc, intensity_score=intensity))

        language_backpain = [
            "I just need something that doesn't destroy my back",
            "I've spent money on chairs before and they all end up hurting",
            "Is there actually a difference or is it all marketing?",
        ]
        for phrase in language_backpain:
            db.add(CustomerLanguage(segment_id=seg_backpain.id, phrase=phrase))

        seg_b2b = Segment(
            business_id=biz.id,
            name="B2B companies upgrading employee workspaces",
            description=(
                "HR managers, office managers, and procurement leads at 10-200 person companies. "
                "Balancing quality, budget, and employee wellbeing. Often comparing against IKEA or Amazon."
            ),
        )
        db.add(seg_b2b)
        db.flush()

        pain_points_b2b = [
            ("Limited budget but employees are complaining about chair comfort", 8),
            ("Hard to find a vendor that handles delivery and setup — not just drop-ship", 7),
            ("Previous furniture purchases broke within 2 years and need replacing", 8),
        ]
        for desc, intensity in pain_points_b2b:
            db.add(PainPoint(segment_id=seg_b2b.id, description=desc, intensity_score=intensity))

        language_b2b = [
            "We need to outfit 20 desks without blowing the budget",
            "Our chairs are falling apart and HR is getting complaints",
            "We want something that looks good and lasts",
        ]
        for phrase in language_b2b:
            db.add(CustomerLanguage(segment_id=seg_b2b.id, phrase=phrase))

        # Founder Preferences
        prefs = [
            (PreferenceType.TONE_BOUNDARY, "Professional but warm, not corporate. Never cold or salesy."),
            (PreferenceType.AVOID_PATTERN, "Never position as cheap or discount-focused. We compete on quality and service, not price."),
            (PreferenceType.STYLE_PREFERENCE, "Advisory voice: recommend what's best for the customer, don't push features. Lead with their situation, then the solution."),
        ]
        for ptype, value in prefs:
            db.add(FounderPreference(business_id=biz.id, pref_type=ptype, value=value))

        # Founder Beliefs
        beliefs = [
            ("Customers are willing to pay more when they trust that someone actually listened to them", BeliefStatus.VALIDATED),
            ("Most furniture content online competes on specs and price. There is almost no content that helps people understand what ergonomics actually means for their body.", BeliefStatus.UNVALIDATED),
        ]
        for text, status in beliefs:
            db.add(FounderBelief(business_id=biz.id, belief_text=text, status=status))

        # Evidence
        evidence = [
            (EvidenceType.OBJECTION, "Price is too high compared to IKEA or Amazon alternatives", "sales_interactions"),
            (EvidenceType.CUSTOMER_DATA, "Customers frequently mention the assembly service as a reason they chose us over competitors", "customer_feedback_2024"),
            (EvidenceType.MARKET_OBSERVATION, "Competitors in the market either compete on price (big-box) or are too luxury/inaccessible — the quality-at-fair-price middle is underserved", "founder_observation"),
        ]
        for etype, content, source in evidence:
            db.add(Evidence(business_id=biz.id, evidence_type=etype, content=content, source_ref=source))

        db.commit()

        print(f"Seed complete: business id={biz.id}")
        print(f"  Products: {chairs.name} (id={chairs.id}), {remodel.name} (id={remodel.id})")
        print(f"  Chair claims: 6")
        print(f"  Remodel claims: 4")
        print(f"  Segments: {seg_backpain.name} (id={seg_backpain.id}), {seg_b2b.name} (id={seg_b2b.id})")
        print(f"  Pain points: 6 across 2 segments")
        print(f"  Customer language: 6 phrases")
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
