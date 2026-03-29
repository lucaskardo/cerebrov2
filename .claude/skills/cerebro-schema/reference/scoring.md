# Opportunity Scoring Reference

## Formula
```
score = (0.5 × claim_confidence_avg) + (0.3 × segment_relevance) + (0.2 × goal_alignment)
```

## claim_confidence_avg
Average confidence of claims with status allowed|caution. Exclude forbidden|needs_validation.

## segment_relevance
- 1.0: segment has ≥2 pain_points AND ≥1 customer_language
- 0.7: ≥1 pain_point AND ≥1 customer_language
- 0.4: ≥1 pain_point, no customer_language
- 0.1: segment exists, no pain_points

## goal_alignment
Keyword match against business.goal:
- differentiation: 1.0 if goal has "awareness"/"brand"/"visibility"/"reach"
- objection: 1.0 if goal has "conversion"/"sales"/"revenue"/"close"
- founder_priority: always 0.8
- No match: 0.5, Floor: 0.3

## Tie-breakers
1. Higher claim_confidence_avg
2. Higher goal_alignment
3. Oldest untested opportunity

## Insufficient data
Skip type if data missing. Generate UP TO 3, never fabricate.
