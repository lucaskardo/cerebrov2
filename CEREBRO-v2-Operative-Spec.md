# CEREBRO v2 — Operative Build Spec

---

## THE ONE QUESTION

Can CEREBRO learn founder-specific judgment well enough that the second brief is materially better than the first?

---

## MVP1 SUCCESS TEST

After one onboarding interview and one structured feedback cycle, CEREBRO generates a second brief that the founder judges as more aligned — in tone, claim safety, or business relevance — than the first.

---

## INVARIANTS

1. Facts, beliefs, recommendations, and generated outputs stay separate.
2. Intelligence logic stays in CEREBRO. The execution adapter only generates drafts.
3. Learning uses deterministic if-then rules. No LLM-driven learning in MVP1.
4. Founder alignment over feature breadth.
5. Every recommendation is explainable.
6. Every learning event writes a mutable state change AND an append-only log entry.

---

## FROZEN MVP1 BOUNDARY

### In scope

business, product, segment, pain_point, product_claim, founder_preference, founder_belief, customer_language, evidence, content_opportunity, content_brief, brief_context_snapshot, content_draft, founder_feedback, belief_update

### Not in scope

competitors, publishing, auth, analytics, dashboards, frontend beyond loop testing, multi-business, non-deterministic learning, Docker, Alembic, CI, Supabase, infrastructure upgrades

---

## FROZEN ENUMS

### product_claim.status
```
allowed | caution | forbidden | needs_validation
```

### product_claim.claim_type
```
differentiation | buying_trigger | outcome | support | objection_counter
```

### founder_feedback.verdict
```
approve | revise | reject
```

### founder_feedback.reason_type
```
none | generic | wrong_audience | wrong_tone | weak_argument | incorrect_claim | not_commercial
```

### evidence.evidence_type
```
customer_data | market_observation | founder_edit | founder_statement | objection
```

### founder_preference.pref_type
```
tone_boundary | avoid_pattern | style_preference | claim_restriction
```

### belief_update.update_type
```
confidence_change | preference_created | preference_updated | claim_status_change | pattern_captured | conflict_flagged
```

### founder_belief.status
```
unvalidated | validated | rejected
```

### content_opportunity.opportunity_type
```
differentiation | objection | founder_priority
```

All enums are Python Enum classes and enforced at the model layer via SQLAlchemy's Enum column type. Claude Code must not invent new values.

Note: field names use `claim_type`, `evidence_type`, `pref_type` to avoid collision with Python's built-in `type`.

---

## DATA ARCHITECTURE: MUTABLE vs. APPEND-ONLY

**Mutable state** (updated in place):
- founder_preference.value
- product_claim.confidence
- product_claim.status
- content_opportunity.confidence

**Append-only** (never updated, never deleted):
- evidence
- founder_feedback
- belief_update
- brief_context_snapshot

Enforcement: append-only is enforced at BOTH the router level (POST only, no PUT/PATCH/DELETE endpoints) AND the service layer (service functions for these entities only expose create methods, never update/delete). Internal code cannot accidentally mutate these entities.

---

## FROZEN ENTITY SCHEMAS

Every MVP1 entity is defined below. These are the implementation contracts. Claude Code follows them exactly.

### business
```
id: int (PK)
name: str (required)
description: text | null
goal: text | null
industry: str | null
created_at: datetime
updated_at: datetime
```

### product
```
id: int (PK)
business_id: FK → business (required)
name: str (required)
description: text | null
created_at: datetime
updated_at: datetime
```

### segment
```
id: int (PK)
business_id: FK → business (required)
name: str (required)
description: text | null
created_at: datetime
updated_at: datetime
```

### pain_point
```
id: int (PK)
segment_id: FK → segment (required)
description: text (required)
intensity_score: int | null (1-10)
created_at: datetime
updated_at: datetime
```

### product_claim
```
id: int (PK)
product_id: FK → product (required)
claim_text: text (required)
claim_type: enum (required)
status: enum (required)
confidence: float | null (0.0–1.0)
created_at: datetime
updated_at: datetime
```

### founder_preference
```
id: int (PK)
business_id: FK → business (required)
pref_type: enum (required)
value: text (required)
created_at: datetime
updated_at: datetime
```

### founder_belief
```
id: int (PK)
business_id: FK → business (required)
belief_text: text (required)
status: enum (required, default: unvalidated)
created_at: datetime
updated_at: datetime
```

### customer_language
```
id: int (PK)
segment_id: FK → segment (required)
phrase: text (required)
created_at: datetime
```

### evidence (append-only)
```
id: int (PK)
business_id: FK → business (required)
evidence_type: enum (required)
content: text (required)
source_ref: str | null
created_at: datetime
```
No updated_at. No update/delete endpoints. No update/delete service methods.

### content_opportunity
```
id: int (PK)
business_id: FK → business (required)
title: str (required)
angle: text (required)
opportunity_type: enum (required)
target_segment_id: FK → segment (required)
primary_pain_point_id: FK → pain_point (required)
product_hook_claim_id: FK → product_claim (required)
business_goal_alignment: float (0.0–1.0)
confidence: float (0.0–1.0, default: 0.50)
why_this_opportunity: text (required)
score: float (computed, 0.0–1.0)
created_at: datetime
updated_at: datetime
```

### content_brief
```
id: int (PK)
opportunity_id: FK → content_opportunity (required)
objective: text (required)
target_segment: text (required)
primary_pain: text (required)
product_hook: text (required)
allowed_claims: JSON list of str (required)
excluded_claims: JSON list of str (required)
tone_guidance: text | null
avoid_patterns: JSON list of str
customer_voice: JSON list of str
known: JSON list of str
assumed: JSON list of str
unknown: JSON list of str
version: int (required, starts at 1)
created_at: datetime
```

### brief_context_snapshot (append-only)
```
id: int (PK)
brief_id: FK → content_brief (required)
segment_id: int (required)
pain_point_ids: JSON list of int
claim_ids: JSON list of int
preference_ids: JSON list of int
customer_language_ids: JSON list of int
evidence_ids: JSON list of int
claim_confidences: JSON dict {str(claim_id): float}
opportunity_confidence: float
created_at: datetime
```
No updated_at. Append-only: no update/delete at router or service layer.

### content_draft
```
id: int (PK)
brief_id: FK → content_brief (required)
body: text (required)
adapter_type: str (required, e.g. "mock_v1")
model_version: str | null
created_at: datetime
```

### founder_feedback (append-only)
```
id: int (PK)
draft_id: FK → content_draft (required)
brief_id: FK → content_brief (required)
verdict: enum (required)
reason_type: enum (required, default: none)
comment: text | null
optional_edit: text | null
created_at: datetime
```
No updated_at. No update/delete endpoints. No update/delete service methods.

### belief_update (append-only)
```
id: int (PK)
business_id: FK → business (required)
feedback_id: FK → founder_feedback | null
update_type: enum (required)
entity_changed: str (required, e.g. "product_claim:5" or "founder_preference:3")
old_value: text | null
new_value: text | null
reason: text (required)
created_at: datetime
```
No updated_at. No create/update/delete public endpoints. Created only by the learning engine internally. Read-only exposure through debug endpoints and services only.

---

## LEARNING RULES ENGINE

### Decision Table

| # | Verdict | Reason Type | Action | Target | Confidence Δ |
|---|---------|-------------|--------|--------|---------------|
| L1 | reject | generic | decrease opportunity confidence | content_opportunity | -0.15 |
| L2 | reject | wrong_audience | decrease opportunity confidence, log segment mismatch | content_opportunity | -0.10 |
| L3 | reject | wrong_tone | see expanded rule below | founder_preference | — |
| L4 | reject | weak_argument | decrease claim confidence, log evidence gap | product_claim | -0.10 |
| L5 | reject | incorrect_claim | set claim status → needs_validation | product_claim | -0.25 |
| L6 | reject | not_commercial | decrease opportunity confidence | content_opportunity | -0.10 |
| L7 | revise | any (with optional_edit) | store edit as evidence (evidence_type: founder_edit) | evidence | — |
| L8 | approve | any | increase opportunity confidence, log pattern | content_opportunity | +0.05 |

### Rule L3 Expanded: wrong_tone

A single wrong_tone rejection can produce up to two preference updates:

1. If the comment contains language about what to AVOID (e.g., "too salesy," "don't be pushy," "stop using jargon"):
   → create or update founder_preference with pref_type = tone_boundary
   → belief_update with update_type = preference_created or preference_updated

2. If the comment contains language about what to FAVOR (e.g., "be more empathetic," "use a warmer tone," "sound like a friend"):
   → create or update founder_preference with pref_type = style_preference
   → belief_update with update_type = preference_created or preference_updated

For MVP1, parsing uses clause-level classification, not whole-comment keyword scan:

1. Split comment into clauses on commas, semicolons, and the word "but."
2. For each clause:
   - If it starts with or contains avoidance markers ("don't", "stop", "never", "too", "not", "no more") → classify as tone_boundary.
   - Else if it contains preference markers ("be more", "use a", "sound like", "prefer", "more") → classify as style_preference.
   - Else → default to tone_boundary.
3. A single feedback event may create one tone_boundary and one style_preference, but never duplicate the same normalized value.
4. Normalization: strip leading/trailing whitespace, lowercase, remove trailing periods.

### Confidence Policy

- New opportunity default: 0.50
- New founder-stated claim default: 0.70
- Max adjustment per event: ±0.25
- Floor: 0.05 (never zero)
- Ceiling: 0.95 (never certain)
- Strong preference creation: requires 2+ consistent signals of same pref_type before the preference is marked as strong (for MVP1, all preferences are created immediately but this counter is tracked for future weighting)
- Conflict handling: when new feedback contradicts an existing preference of the same pref_type:
  1. Write an evidence entry (evidence_type = founder_statement) capturing the contradictory signal
  2. Write a belief_update with update_type = conflict_flagged
  3. Do NOT overwrite the existing preference
  4. Both preferences coexist until founder resolves manually

### Implementation

File: `app/services/learning_engine.py`

```python
def apply_learning_rules(
    feedback: FounderFeedback,
    snapshot: BriefContextSnapshot,
    db: Session
) -> list[BeliefUpdate]:
```

Pure function. No LLM calls. No randomness. Every call writes at least one belief_update record. All confidence changes are clamped to [0.05, 0.95] after adjustment.

---

## OPPORTUNITY SCORING

### Formula

```
score = (0.5 × claim_confidence_avg) + (0.3 × segment_relevance) + (0.2 × goal_alignment)
```

All components on 0.0–1.0 scale.

### Component Definitions

**claim_confidence_avg** — Average confidence of product_claims used by this opportunity. Only claims with status `allowed` or `caution` are included. If no eligible claims exist, this component = 0.0.

**segment_relevance** — Based on the opportunity's target segment:
- 1.0 if segment has ≥2 pain_points AND ≥1 customer_language entry
- 0.7 if segment has ≥1 pain_point AND ≥1 customer_language entry
- 0.4 if segment has ≥1 pain_point but no customer_language
- 0.1 if segment exists but has no pain_points

**goal_alignment** — Simple keyword match against business.goal:
- 1.0 if the opportunity type directly serves the goal (differentiation when goal mentions "awareness"/"brand"; objection when goal mentions "conversion"/"sales"/"revenue"; founder_priority always scores 0.8)
- 0.5 if no keyword match but the opportunity type is not contradicted
- 0.3 default floor

### Tie-breakers (when scores are equal)
1. Higher claim_confidence_avg
2. Higher goal_alignment
3. Oldest untested opportunity

### Insufficient data handling

The opportunity engine generates UP TO 3 opportunities, one per type. If insufficient data exists for a type, that type is skipped:
- Differentiation: requires ≥1 product_claim with claim_type = differentiation and status ∈ {allowed, caution}
- Objection: requires ≥1 evidence with evidence_type = objection
- Founder-priority: requires business.goal to be non-null

If only 1 or 2 opportunities can be generated, that's fine. The system never fabricates opportunities from insufficient data.

---

## BRIEF COMPILER: CONTEXT SELECTION

When multiple entities of the same type exist, the brief compiler selects using these rules:

**Pain points:** Select the top 2 by intensity_score (descending). If no intensity_score, select the 2 most recently created.

**Claims:** Select up to 2 claims that match the opportunity's product_hook_claim_id first, then the highest-confidence claims with status = allowed. Never include claims with status = forbidden. Include claims with status = caution but flag them in the "assumed" list.

**Customer language:** Include all customer_language entries for the target segment (typically few).

**Preferences:** Include all founder_preferences for the business (typically few in MVP1).

**Evidence:** Include up to 3 most recent evidence entries relevant to the opportunity's claim or segment.

### Known / Assumed / Unknown Classification

Computed at brief compilation time, not stored separately:

- **Known:** product_claims with status = allowed AND confidence ≥ 0.70 AND backed by ≥1 evidence entry
- **Assumed:** product_claims with status = allowed AND confidence < 0.70, OR claims with status = caution, OR founder_beliefs with status = unvalidated
- **Unknown:** explicit gaps, computed as:
  - "No customer language for this segment" (if customer_language count = 0)
  - "No evidence supporting [claim_text]" (for claims with zero evidence entries)
  - "Founder belief unvalidated: [belief_text]" (for beliefs with status = unvalidated)

---

## MOCK DRAFT ADAPTER

File: `app/adapters/content_tool.py`

```python
def generate_draft(brief: ContentBrief) -> dict:
    return {
        "body": (
            f"[MOCK DRAFT — {brief.objective}]\n\n"
            f"TARGET: {brief.target_segment}\n"
            f"PAIN: {brief.primary_pain}\n"
            f"HOOK: {brief.product_hook}\n\n"
            f"TONE: {brief.tone_guidance or 'No tone guidance set'}\n"
            f"AVOID: {', '.join(brief.avoid_patterns) if brief.avoid_patterns else 'None'}\n"
            f"CLAIMS: {', '.join(brief.allowed_claims)}\n"
            f"VOICE: {', '.join(brief.customer_voice) if brief.customer_voice else 'None'}\n\n"
            f"KNOWN: {', '.join(brief.known) if brief.known else 'None'}\n"
            f"ASSUMED: {', '.join(brief.assumed) if brief.assumed else 'None'}\n"
            f"GAPS: {', '.join(brief.unknown) if brief.unknown else 'None'}"
        ),
        "adapter_type": "mock_v1",
        "model_version": None,
    }
```

The mock adapter echoes the brief transparently. The founder evaluates context selection quality, not writing quality. Writing quality is the execution layer's future job.

---

## V1 vs V2 COMPARISON

### Function

```python
def compare_briefs(
    v1: ContentBrief,
    v2: ContentBrief,
    snapshot_v1: BriefContextSnapshot,
    snapshot_v2: BriefContextSnapshot,
) -> dict:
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
```

### Expected changes by feedback type

| Feedback | V2 must show at least |
|---|---|
| reject + wrong_tone | tone_guidance differs OR avoid_patterns grew |
| reject + incorrect_claim | claim moved from allowed to excluded |
| reject + weak_argument | claim moved from known to assumed (confidence dropped) |
| reject + wrong_audience | may show different pain point if alternatives exist |
| reject + generic | confidence_v2 < confidence_v1 |
| reject + not_commercial | confidence_v2 < confidence_v1 |
| revise + edit | evidence stored (may surface in customer_voice) |
| approve | confidence_v2 > confidence_v1 |

If the comparison dict shows zero relevant changes after a reject, the learning engine has a bug.

---

## ONBOARDING INTERVIEW

### API Design

Single endpoint: `POST /businesses/{id}/onboard`

Request body:
```json
{
  "product_name": "BackRest Pro Mattress",
  "product_description": "Premium mattress for back pain",
  "answers": {
    "differentiation": "Only mattress with adaptive lumbar zone",
    "ideal_customer": "Office workers 30-50 with chronic back pain who wake up stiff",
    "forbidden_claims": "Never say cheapest. Never say cures back pain.",
    "tone_avoid": "Never sound like a used car salesman or a clickbait article",
    "buying_trigger": "Customers buy because they tried everything else and this actually works",
    "top_objection": "Price is too high compared to Casper and Purple"
  },
  "optional_answers": {
    "customer_words": "I just want to wake up without pain",
    "misconception": "People think expensive mattresses are all marketing",
    "best_outcome": "Customers report 90% reduction in morning stiffness within 30 days",
    "writer_mistakes": "Previous writers always led with features instead of the pain"
  }
}
```

### Entity mapping (deterministic, no AI)

| Answer field | Creates |
|---|---|
| product_name + description | product |
| differentiation | product_claim (claim_type: differentiation, status: allowed) |
| ideal_customer | segment (name parsed from answer) + pain_point |
| forbidden_claims | product_claim(s) (status: forbidden), split by sentence |
| tone_avoid | founder_preference (pref_type: tone_boundary) |
| buying_trigger | product_claim (claim_type: buying_trigger, status: allowed) |
| top_objection | evidence (evidence_type: objection) + pain_point |
| customer_words | customer_language entry per sentence |
| misconception | founder_belief (status: unvalidated) |
| best_outcome | product_claim (claim_type: outcome, status: allowed) |
| writer_mistakes | founder_preference (pref_type: avoid_pattern) |

Parsing rules: split multi-sentence answers on periods or "Never" keyword. Each independent claim/preference becomes its own entity. No AI interpretation — if parsing is ambiguous, store the full text as a single entity.

---

## DEBUG REPORT

Endpoint: `GET /opportunities/{id}/debug`

```json
{
  "opportunity_id": 42,
  "opportunity_type": "differentiation",
  "score": 0.72,
  "score_breakdown": {
    "claim_confidence_avg": 0.80,
    "segment_relevance": 0.70,
    "goal_alignment": 0.60,
    "formula": "(0.5 × 0.80) + (0.3 × 0.70) + (0.2 × 0.60) = 0.72"
  },
  "entities_used": {
    "segment": {"id": 1, "name": "Office workers with chronic back pain"},
    "pain_points": [{"id": 3, "description": "Wakes up with stiffness every morning"}],
    "claims": [{"id": 5, "text": "Only mattress with adaptive lumbar zone", "status": "allowed", "confidence": 0.80}],
    "preferences_applied": [{"id": 2, "pref_type": "tone_boundary", "value": "Never sound like a used car salesman"}]
  },
  "changes_since_last_brief": [
    {"belief_update_id": 12, "update_type": "preference_created", "reason": "Tone preference added after wrong_tone rejection"}
  ]
}
```

---

## SEED FIXTURE: ACME SLEEP CO

File: `scripts/seed_acme.py`

Uses SQLAlchemy session directly via `app.db.session`. Run with: `python -m scripts.seed_acme`

Creates:
- 1 business (Acme Sleep Co)
- 1 product (BackRest Pro Mattress)
- 6 product_claims (mixed statuses and types)
- 1 segment
- 2 pain_points
- 3 customer_language entries
- 3 founder_preferences
- 2 founder_beliefs
- 3 evidence entries

Full data matches the seed data from the earlier version of this spec. The seed script is idempotent — running it twice does not create duplicates (check by business name before inserting).

---

## FIRST-LOOP CONTRACT

```
1. Run seed_acme.py → all entities created, verified by count
2. Generate opportunities → up to 3, ranked by score formula
3. Select top opportunity → compile brief V1, create context snapshot V1
4. Generate mock draft V1 → adapter echoes brief V1
5. Submit feedback: verdict=reject, reason_type=wrong_tone, comment="too salesy, be more empathetic"
6. Learning engine runs:
   → creates founder_preference (pref_type=tone_boundary, value="don't be salesy")
   → creates founder_preference (pref_type=style_preference, value="be more empathetic")
   → writes 2 belief_update entries
7. Regenerate brief V2 for same opportunity (version=2), create snapshot V2
8. Run compare_briefs(V1, V2, snapshot_v1, snapshot_v2)
9. Assert: tone_changed=True OR avoid_patterns grew
10. Generate mock draft V2 → adapter echoes updated brief
```

Step 9 is the acceptance test.

---

## BUILD GATES

### GATE 1: Foundation

| # | Task | Exit Criteria |
|---|------|---------------|
| 1.1 | Replace CLAUDE.md with final version | File matches spec |
| 1.2 | Update current-phase.md | Says "Gate 1 — Foundation, in progress" |
| 1.3 | Enable auto memory | settings.json has autoMemoryEnabled: true |
| 1.4 | Add Python Enums for product_claim (status + claim_type) and content_opportunity (opportunity_type) | Enum columns, DB rejects bad values |
| 1.5 | Add goal + industry fields to Business model + schema | Migration-free (create_all) |
| 1.6 | Create models + schemas: founder_preference, founder_belief, customer_language | Models exist, schemas validate |
| 1.7 | Create model + schema: evidence (append-only enforcement at service + router) | POST only, no update/delete |
| 1.8 | Create models + schemas: content_opportunity, content_brief, brief_context_snapshot (append-only) | Models with JSON fields work |
| 1.9 | Create models + schemas: content_draft, founder_feedback (append-only), belief_update (append-only, no public create endpoint, read via debug) | Enforcement verified |
| 1.10 | Create service layer template: business_service.py | create + get_by_id pattern |
| 1.11 | Create seed script: scripts/seed_acme.py | Idempotent, all entities created |
| 1.12 | Server starts clean, health returns 200, all tables created | uvicorn runs |

Exit: All 12 items green. Seed runs. Server starts.

### GATE 2: First Learning Loop

| # | Task | Exit Criteria |
|---|------|---------------|
| 2.1 | Onboarding service (POST /businesses/{id}/onboard) | Creates entities from answer fields |
| 2.2 | Opportunity engine: up to 3 types, scoring formula | Returns ranked list with why + score breakdown |
| 2.3 | Brief compiler: context selection + snapshot + known/assumed/unknown | Brief has all frozen fields |
| 2.4 | Mock draft adapter | Returns structured placeholder |
| 2.5 | Feedback capture service | Stores immutably with all frozen fields |
| 2.6 | Learning engine (all 8 rules + L3 expansion) | Rules fire correctly |
| 2.7 | Debug report endpoint | Returns traceability JSON |
| 2.8 | Brief comparison utility (compare_briefs) | Returns diff dict with snapshots |
| 2.9 | Full loop with Acme: steps 1-10 of contract | Executes without errors |
| 2.10 | V2 brief differs from V1 per comparison | Assert passes |

Exit: Loop runs. V2 reflects feedback. Debug report explains why.

### GATE 3: Real Validation

| # | Task | Exit Criteria |
|---|------|---------------|
| 3.1 | Onboard your real business | Real data in system |
| 3.2 | Generate real opportunities | Non-generic results |
| 3.3 | One full feedback cycle | V2 reflects your judgment |
| 3.4 | Fix issues from real usage | Loop works for real data |
| 3.5 | Tests for learning_engine.py | Core rules covered |
| 3.6 | Cleanup | Code is maintainable |

Exit: You judge V2 as more aligned than V1 for your real business.

---

## NEXT STEPS (exact order, one at a time)

```
Step 1:  Drop in CLAUDE.md, current-phase.md, enable auto memory.
Step 2:  Add Python Enums to product_claim (status + claim_type).
Step 3:  Add goal + industry to Business model + schema.
Step 4:  Create founder_preference, founder_belief, customer_language models + schemas + create/get endpoints.
Step 5:  Create evidence model + schema + POST-only endpoint.
Step 6:  Create content_opportunity, content_brief, brief_context_snapshot models + schemas.
Step 7:  Create content_draft, founder_feedback, belief_update models + schemas.
Step 8:  Create seed script (scripts/seed_acme.py).
Step 9:  Build opportunity_service.py (3 types + scoring formula + ranking).
Step 10: Build brief_service.py (compiler + snapshot + known/assumed/unknown).
Step 11: Build mock adapter in app/adapters/content_tool.py.
Step 12: Build feedback_service.py (capture + immutable storage).
Step 13: Build learning_engine.py (8 rules + L3 expansion + confidence policy).
Step 14: Build debug_service.py + compare_briefs in brief_service.py.
Step 15: Run full loop with Acme seed data. Assert V2 ≠ V1.
```
