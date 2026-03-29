"""Execution-layer boundary for draft generation.

CEREBRO calls this adapter; the content tool lives behind it.
Do not put business logic here.

For MVP1, this is a mock that echoes the brief transparently so the
founder evaluates context selection quality, not writing quality.
"""

from app.models.content_brief import ContentBrief


def generate_draft(brief: ContentBrief) -> dict:
    """Generate a mock draft from a brief. Returns dict ready for ContentDraft creation."""
    tone = brief.tone_guidance or "No tone guidance set"
    avoid = ", ".join(brief.avoid_patterns) if brief.avoid_patterns else "None"
    claims = ", ".join(brief.allowed_claims) if brief.allowed_claims else "None"
    voice = ", ".join(brief.customer_voice) if brief.customer_voice else "None"
    known = ", ".join(brief.known) if brief.known else "None"
    assumed = ", ".join(brief.assumed) if brief.assumed else "None"
    gaps = ", ".join(brief.unknown) if brief.unknown else "None"

    body = (
        f"[MOCK DRAFT — {brief.objective}]\n\n"
        f"TARGET: {brief.target_segment}\n"
        f"PAIN: {brief.primary_pain}\n"
        f"HOOK: {brief.product_hook}\n\n"
        f"TONE: {tone}\n"
        f"AVOID: {avoid}\n"
        f"CLAIMS: {claims}\n"
        f"VOICE: {voice}\n\n"
        f"KNOWN: {known}\n"
        f"ASSUMED: {assumed}\n"
        f"GAPS: {gaps}"
    )

    return {
        "body": body,
        "adapter_type": "mock_v1",
        "model_version": None,
    }
