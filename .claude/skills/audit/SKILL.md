---
name: audit
description: Review the CEREBRO codebase for scope drift, architecture violations, and quality issues. Use when the user says /audit or asks to review the code.
allowed-tools: Read, Grep, Glob
---

# Audit CEREBRO Codebase

Read `.claude/memory/current-phase.md` and `.claude/memory/decisions.md` first.

Then inspect the codebase and report:

## 1. Scope drift
- Files or features beyond the current gate?
- Code that belongs to a future gate?
- Unnecessary abstractions or premature optimizations?

## 2. Architecture violations
- Intelligence logic mixed with the content adapter?
- Beliefs treated as facts anywhere?
- Traceability chain intact (opportunity → brief → snapshot → draft → feedback → belief_update)?
- product_claim.status and other enums enforced via Python Enum?
- Append-only enforcement on evidence, founder_feedback, belief_update, brief_context_snapshot?

## 3. Code quality
- Files over ~200 lines that should be split?
- Functions without type hints?
- Silent error swallowing?

## 4. Missing pieces
- What's needed to complete the current gate?

## 5. Top 3 recommendations
Ranked by impact. Be specific: file names, line numbers, concrete suggestions.
Do not suggest features from future gates.
