---
name: implement
description: Implement a specific CEREBRO task. Use when the user says /implement or asks to build, create, or add a feature. Reads current phase and decisions before planning.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, MultiEdit
---

# Implement a CEREBRO Task

Before starting, read these files silently:
1. `.claude/memory/current-phase.md` — what gate we're in
2. `.claude/memory/decisions.md` — decisions already made
3. `CLAUDE.md` — frozen enums and architecture rules

Then implement ONLY what is described in: $ARGUMENTS

## Rules
- Implement exactly what was asked, nothing more
- Vertical slices: model → schema → service → endpoint when applicable
- Respect all frozen enums in `app/core/enums.py` — do not invent new values
- evidence, founder_feedback, belief_update, brief_context_snapshot are append-only (POST only, no PUT/PATCH/DELETE at router AND service layer)
- Keep CEREBRO intelligence logic separate from the content adapter
- Prefer deterministic logic over complex abstractions
- Only add create + get_by_id endpoints unless the task explicitly requires more

## After implementing, report:
1. **Summary:** What was done (2-3 sentences)
2. **Files changed:** List of files created or modified
3. **Commands to run:** Setup or test commands if needed
4. **Assumptions:** What you assumed that wasn't explicitly stated
5. **Scope check:** Confirm you did not add anything beyond the request
