---
name: compound
description: Capture learnings after completing a feature or gate. Updates decisions and current-phase files. Use when the user says /compound or after finishing a major task.
allowed-tools: Read, Write, Edit
---

# Compound — Capture What Was Learned

## 1. What was solved
- What problem did this implementation solve?
- What approach was taken?

## 2. Patterns discovered
- Reusable patterns? (e.g., "all services follow this structure")
- Patterns to avoid? (e.g., "putting validation in the router causes X")

## 3. Gotchas found
- What went wrong or almost went wrong?
- Add any new gotcha to `.claude/rules/scope-guard.md`

## 4. Decisions to record
- New decisions made? Add them to `.claude/memory/decisions.md` using the format:
  `## D00N: [title]`
  `**Decision:** ...`
  `**Why:** ...`
  `**Rejected:** ...`

## 5. Phase update
- Is the current gate done? If yes, update `.claude/memory/current-phase.md` to the next gate.

Keep it short. 5 minutes of capture saves 30 minutes next time.
