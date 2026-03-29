"""Frozen enums for CEREBRO v2.

All enum values are frozen per the operative build spec.
Do not add new values without updating the spec first.
"""

import enum


class ClaimStatus(str, enum.Enum):
    ALLOWED = "allowed"
    CAUTION = "caution"
    FORBIDDEN = "forbidden"
    NEEDS_VALIDATION = "needs_validation"


class ClaimType(str, enum.Enum):
    DIFFERENTIATION = "differentiation"
    BUYING_TRIGGER = "buying_trigger"
    OUTCOME = "outcome"
    SUPPORT = "support"
    OBJECTION_COUNTER = "objection_counter"


class FeedbackVerdict(str, enum.Enum):
    APPROVE = "approve"
    REVISE = "revise"
    REJECT = "reject"


class FeedbackReasonType(str, enum.Enum):
    NONE = "none"
    GENERIC = "generic"
    WRONG_AUDIENCE = "wrong_audience"
    WRONG_TONE = "wrong_tone"
    WEAK_ARGUMENT = "weak_argument"
    INCORRECT_CLAIM = "incorrect_claim"
    NOT_COMMERCIAL = "not_commercial"


class EvidenceType(str, enum.Enum):
    CUSTOMER_DATA = "customer_data"
    MARKET_OBSERVATION = "market_observation"
    FOUNDER_EDIT = "founder_edit"
    FOUNDER_STATEMENT = "founder_statement"
    OBJECTION = "objection"


class PreferenceType(str, enum.Enum):
    TONE_BOUNDARY = "tone_boundary"
    AVOID_PATTERN = "avoid_pattern"
    STYLE_PREFERENCE = "style_preference"
    CLAIM_RESTRICTION = "claim_restriction"


class BeliefUpdateType(str, enum.Enum):
    CONFIDENCE_CHANGE = "confidence_change"
    PREFERENCE_CREATED = "preference_created"
    PREFERENCE_UPDATED = "preference_updated"
    CLAIM_STATUS_CHANGE = "claim_status_change"
    PATTERN_CAPTURED = "pattern_captured"
    CONFLICT_FLAGGED = "conflict_flagged"


class BeliefStatus(str, enum.Enum):
    UNVALIDATED = "unvalidated"
    VALIDATED = "validated"
    REJECTED = "rejected"


class OpportunityType(str, enum.Enum):
    DIFFERENTIATION = "differentiation"
    OBJECTION = "objection"
    FOUNDER_PRIORITY = "founder_priority"
