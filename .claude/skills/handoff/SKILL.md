---
name: handoff
description: Generate a structured handoff summary for the next session. Use when the user says /handoff or when a session is getting long.
allowed-tools: Read, Grep, Glob
---

# Handoff — Session Summary

Generate a summary that can be pasted at the start of the next session.

## 1. What was accomplished
- Files created or modified
- Features implemented
- Commands that need to be run

## 2. Current state
- What gate are we in?
- Is it complete? What remains?
- Does `.claude/memory/current-phase.md` need updating?

## 3. Decisions made
- New decisions, formatted for `.claude/memory/decisions.md`

## 4. Known issues
- Bugs found but not fixed
- TODOs left in code
- Edge cases discovered

## 5. Next session should start with
- Exact task to pick up
- Context needed
- Files to look at first

Keep it concise. This gets pasted into a new session.
