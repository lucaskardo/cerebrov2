---
name: cerebro-schema
description: Reference for CEREBRO entity schemas, frozen enums, scoring formula, and learning rules. Use when implementing entities, the opportunity engine, brief compiler, learning engine, or any schema-related work.
---

# CEREBRO Schema Reference

When implementing any CEREBRO entity, scoring logic, or learning rule, read the detailed reference:

- **Entity schemas:** See `reference/entities.md` for all 15 frozen entity definitions
- **Learning rules:** See `reference/learning-rules.md` for the decision table and confidence policy
- **Scoring formula:** See `reference/scoring.md` for opportunity ranking

Do not invent new enum values. Do not add fields not in the frozen schemas.
All enums are defined in `app/core/enums.py`.
