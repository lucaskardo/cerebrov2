# Learning Rules Reference

## Decision Table

| # | Verdict | Reason | Action | Target | Δ Confidence |
|---|---------|--------|--------|--------|-------------|
| L1 | reject | generic | decrease opp confidence | content_opportunity | -0.15 |
| L2 | reject | wrong_audience | decrease opp confidence | content_opportunity | -0.10 |
| L3 | reject | wrong_tone | parse clauses → create/update preferences | founder_preference | — |
| L4 | reject | weak_argument | decrease claim confidence | product_claim | -0.10 |
| L5 | reject | incorrect_claim | set status → needs_validation | product_claim | -0.25 |
| L6 | reject | not_commercial | decrease opp confidence | content_opportunity | -0.10 |
| L7 | revise | any (with edit) | store as evidence (founder_edit) | evidence | — |
| L8 | approve | any | increase opp confidence | content_opportunity | +0.05 |

## L3 Expanded: wrong_tone parsing

1. Split comment on commas, semicolons, and "but"
2. Each clause: avoidance markers → tone_boundary; preference markers → style_preference; else → tone_boundary
3. Avoidance markers: "don't", "dont", "stop", "never", "too ", "not ", "no more"
4. Preference markers: "be more", "use a", "sound like", "prefer", "more "
5. Max one tone_boundary + one style_preference per feedback. Deduplicate normalized values.

## Confidence Policy

- Floor: 0.05, Ceiling: 0.95
- Max adjustment per event: ±0.25
- New opportunity default: 0.50
- New founder-stated claim default: 0.70
- Conflict: don't overwrite existing preference. Write evidence + belief_update with type=conflict_flagged.

## Implementation

File: `app/services/learning_engine.py`
Pure function, no LLM, no randomness. Every call writes ≥1 belief_update.
