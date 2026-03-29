# CEREBRO v2

CEREBRO is a business intelligence engine. Intelligence layer (this codebase) and execution layer (content adapter) are strictly separated.

## Current Phase
See `.claude/memory/current-phase.md`

## Before each task
1. Read `.claude/memory/current-phase.md`
2. Read `.claude/memory/decisions.md`
3. Confirm the task fits the active gate
4. Only then plan edits

## Stack
Python 3.11+ · FastAPI · PostgreSQL · SQLAlchemy · Pydantic

## Commands
- Run: `uvicorn app.main:app --reload`
- Syntax check: `python -m compileall app`
- Tests: `python -m pytest` (when they exist)

## Architecture (never violate)
- Intelligence layer: knowledge, reasoning, context selection, briefs, feedback, learning
- Execution layer: draft generation only (adapter in app/adapters/)
- Business logic NEVER goes in the adapter
- Facts ≠ beliefs ≠ recommendations ≠ outputs

## Frozen enums (do not invent new values)
- product_claim.status: allowed | caution | forbidden | needs_validation
- product_claim.claim_type: differentiation | buying_trigger | outcome | support | objection_counter
- founder_feedback.verdict: approve | revise | reject
- founder_feedback.reason_type: none | generic | wrong_audience | wrong_tone | weak_argument | incorrect_claim | not_commercial
- evidence.evidence_type: customer_data | market_observation | founder_edit | founder_statement | objection
- founder_preference.pref_type: tone_boundary | avoid_pattern | style_preference | claim_restriction
- belief_update.update_type: confidence_change | preference_created | preference_updated | claim_status_change | pattern_captured | conflict_flagged
- content_opportunity.opportunity_type: differentiation | objection | founder_priority
- founder_belief.status: unvalidated | validated | rejected

## Schema rules
- content_opportunity must include why_this_opportunity
- brief = selected context, not a context dump
- evidence, founder_feedback, belief_update, brief_context_snapshot are append-only (POST only — no PUT/PATCH/DELETE at router AND service layer)

## Implementation rules
- Vertical slices: model → schema → service → endpoint
- Prefer files under ~200 lines; split only when it improves clarity
- Type hints on all function signatures
- Deterministic logic first. AI only when rules are insufficient.
- Only implement create + get_by_id endpoints unless the active task requires more

## Do NOT
- Add Docker, auth, Alembic, CI, metrics, publishing, analytics, competitors
- Mix intelligence logic with the content adapter
- Expand scope beyond the current request
- Invent new enum values not listed above

## After implementing
Report: summary, files changed, commands to run, assumptions.

## When compacting
Preserve: current phase, files modified this session, active task, test status.

## Reference
- Decisions: `.claude/memory/decisions.md`
- Architecture: `.claude/rules/architecture.md`
- Scope traps: `.claude/rules/scope-guard.md`
