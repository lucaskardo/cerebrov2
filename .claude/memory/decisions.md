# Decisions Log

Record architectural and design decisions here so Claude Code never contradicts them.

## Format
Each decision: what was decided, why, and what alternatives were rejected.

---

## D001: Two-layer architecture
**Decision:** CEREBRO (intelligence) and content tool (execution) are separate layers with a clean adapter interface.
**Why:** The content tool is replaceable. The intelligence layer is the product. Mixing them creates vendor lock-in.
**Rejected:** Single monolithic system where generation logic lives inside CEREBRO.

## D002: MVP1 proves founder alignment, not market performance
**Decision:** MVP1 success = founder feels content understands the business + corrections decrease. No traffic/conversion metrics in MVP1.
**Why:** Validate the brain works before measuring market impact.
**Rejected:** Including analytics and publishing in MVP1.

## D003: Content adapter is mocked first
**Decision:** Start with a mock adapter that returns placeholder drafts. Real LLM integration comes after the loop works.
**Why:** The loop (opportunity → brief → draft → feedback → update) is the core innovation. The writing part is commodity.
**Rejected:** Building real LLM integration from day 1.

## D004: Typed feedback, not free text only
**Decision:** Founder feedback uses verdict (approve/reject/revise) + reason_type (generic/wrong_audience/wrong_tone/weak_argument/incorrect_claim/not_commercial) + optional comment.
**Why:** Structured feedback enables structured learning. "Make it better" teaches nothing.
**Rejected:** Open text-only feedback.

## D005: Selected context, not context dump
**Decision:** Brief compiler uses minimum relevant context (1 segment, 1-2 pain points, 1-2 claims, max 2 competitors).
**Why:** More context is not better context. Selected context produces better output.
**Rejected:** Dumping all business knowledge into every brief.

## D006: Python + FastAPI + PostgreSQL
**Decision:** Backend stack is Python 3.11+, FastAPI, PostgreSQL, SQLAlchemy, Pydantic.
**Why:** Fast to build, well-supported, Lucas can maintain it.
**Rejected:** Node.js (less familiar for this use case), Django (too heavy).

## D007: Vertical slices, not horizontal layers
**Decision:** Build one feature end-to-end before starting the next. Not "all models first, then all services."
**Why:** Faster feedback, catches integration issues early, always has something working.
**Rejected:** Horizontal build (create all 20 models, then all services, then all endpoints).

## D008: Mutable state vs append-only log
**Decision:** Learning uses two data patterns: mutable state tables (current understanding) and append-only log tables (evidence trail). evidence, founder_feedback, belief_update, and brief_context_snapshot are append-only — POST only, no update/delete at router AND service layer.
**Why:** Makes learning debuggable. "Why does CEREBRO think this?" → read current state. "How did it get there?" → read the log.
**Rejected:** Single mutable tables where history is overwritten.

## D009: Deterministic learning rules with confidence policy
**Decision:** 8 if-then rules in learning_engine.py. Confidence floor 0.05, ceiling 0.95, max ±0.25 per event. No LLM-driven learning in MVP1.
**Why:** Deterministic rules are testable, debuggable, and predictable. AI learning can come later when the base loop proves value.
**Rejected:** LLM-based interpretation of feedback.

## D010: Gates, not phases
**Decision:** Build is organized into 3 gates with explicit exit criteria. Gate 1: Foundation. Gate 2: First learning loop. Gate 3: Real validation. Cannot proceed until all items in a gate are green.
**Why:** Gates prevent drift. Phases invite "I'll fix that later." Gates force completion.
**Rejected:** Linear phase-based plan.

## D011: 9 frozen enums in app/core/enums.py
**Decision:** All enum values are frozen and centralized. Claude Code must not invent new values.
**Why:** The learning engine depends on a closed set of values. Ad-hoc strings break rule matching.
**Rejected:** Using plain strings with validation scattered across models.

## D012: Exactly 3 opportunity types
**Decision:** MVP1 generates only differentiation, objection, and founder_priority opportunities.
**Why:** Narrower output is more debuggable. 3 types are enough to prove the loop.
**Rejected:** Open-ended opportunity generation.

## D013: No competitors in MVP1
**Decision:** Competitor entities are excluded from MVP1 scope entirely.
**Why:** Founder alignment loop doesn't need competitor data. Adding it increases complexity without improving the core test.
**Rejected:** Including competitor_claim in MVP1.

## D014: No virtual environment — system Python only
**Decision:** Dependencies installed into system Python 3 via `pip3`. No venv in the project root.
**Why:** This is how the environment was set up during Gate 2 validation. Creating a venv now would require reinstalling everything.
**Rejected:** Creating a venv mid-project.

## D015: Gate 2 acceptance test passed without server running
**Decision:** `run_first_loop.py` imports and calls services directly — it does not require `uvicorn` to be running.
**Why:** The acceptance test script bypasses HTTP entirely and exercises the service layer. This is faster and simpler for validation.
**Rejected:** Requiring a live server for the acceptance test.

---

## How to add new decisions
When a significant decision is made during a session, add it here with the format above. Update this file, don't just mention it in conversation.
