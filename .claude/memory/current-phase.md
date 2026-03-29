# Current Phase

## Active: Gate 3 — Real Validation

## Status: Not started

## Gate 2 exit — PASSED
- All 15 tables created from `Base.metadata.create_all`
- Seed populated: business, product, 6 claims, 1 segment, 2 pain points, 3 customer language entries, 3 preferences, 2 beliefs, 3 evidence
- Acceptance test (`run_first_loop.py`) passed:
  - 3 opportunities generated (objection scored highest at 0.925)
  - Brief V1 compiled, mock draft generated
  - `wrong_tone` rejection triggered 2 belief updates (conflict_flagged + preference_updated)
  - Brief V2 compiled with updated tone guidance
  - `compare_briefs` returned `tone_changed=True`

## What exists (Gates 1 + 2)
- All 15 MVP1 entity models with frozen enums
- All Pydantic schemas
- All routes including append-only enforcement
- Service layer: opportunity, brief, feedback, learning (8 rules), debug
- Mock draft adapter
- Workflow routes
- Seed script: scripts/seed_acme.py
- Acceptance test: scripts/run_first_loop.py
- 9 frozen enums in app/core/enums.py

## Gate 3 objective
Onboard the founder's real business. Replace ACME seed data with actual business data and run the loop against real opportunities.

## Gate 3 steps
1. Ask founder the 6 mandatory onboarding questions (one at a time)
2. Build a seed script for the real business (scripts/seed_real.py)
3. Run the seed
4. Run the acceptance test against real data
5. Validate: does the brief feel like it understands the actual business?
6. Collect first real feedback and verify learning fires

## Gate 3 exit criteria
- Real business seeded without errors
- Opportunity engine generates plausible opportunities for the real business
- Brief feels accurate to founder (not generic)
- At least one feedback + belief update cycle completes on real data

## Next gate
Gate 4: Real LLM integration — replace mock adapter with actual draft generation
