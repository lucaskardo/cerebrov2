# CEREBRO Entity Schemas (frozen)

## Frozen Enums (in app/core/enums.py)
- product_claim.status: allowed | caution | forbidden | needs_validation
- product_claim.claim_type: differentiation | buying_trigger | outcome | support | objection_counter
- founder_feedback.verdict: approve | revise | reject
- founder_feedback.reason_type: none | generic | wrong_audience | wrong_tone | weak_argument | incorrect_claim | not_commercial
- evidence.evidence_type: customer_data | market_observation | founder_edit | founder_statement | objection
- founder_preference.pref_type: tone_boundary | avoid_pattern | style_preference | claim_restriction
- belief_update.update_type: confidence_change | preference_created | preference_updated | claim_status_change | pattern_captured | conflict_flagged
- founder_belief.status: unvalidated | validated | rejected
- content_opportunity.opportunity_type: differentiation | objection | founder_priority

## Mutable entities
business, product, segment, pain_point, product_claim, founder_preference, founder_belief, customer_language, content_opportunity, content_brief, content_draft

## Append-only entities (POST only, no update/delete at router AND service)
evidence, founder_feedback, belief_update, brief_context_snapshot

## Key schemas

### founder_feedback
id, draft_id(FK), brief_id(FK), verdict(enum), reason_type(enum, default:none), comment(nullable), optional_edit(nullable), created_at

### belief_update
id, business_id(FK), feedback_id(FK nullable), update_type(enum), entity_changed(str), old_value(nullable), new_value(nullable), reason(text), created_at
No public create endpoint. Created only by learning engine. Read-only via debug.

### content_brief
id, opportunity_id(FK), objective, target_segment, primary_pain, product_hook, allowed_claims(JSON), excluded_claims(JSON), tone_guidance(nullable), avoid_patterns(JSON), customer_voice(JSON), known(JSON), assumed(JSON), unknown(JSON), version(int), created_at

### brief_context_snapshot
id, brief_id(FK), segment_id, pain_point_ids(JSON), claim_ids(JSON), preference_ids(JSON), customer_language_ids(JSON), evidence_ids(JSON), claim_confidences(JSON dict), opportunity_confidence(float), created_at
