# CEREBRO — Project Instructions

## Architecture

- **CEREBRO** is the intelligence layer: reasoning, alignment, strategy, decisions.
- **Content tool** is the execution layer: draft generation and formatting only. Keep it behind the adapter boundary.
- These two layers must remain separate from day one.

## MVP1 Priority

Founder-alignment loop first. Nothing else.

## Code Rules

- Keep code simple and modular.
- Avoid overengineering.
- Use deterministic logic first. Reach for AI only when rule-based logic is insufficient.
- Every next step should favor a small vertical slice over horizontal scaffolding.

## What is NOT in scope yet

- Dashboards or admin UI
- Authentication or user management
- Docker or container orchestration
- Publishing automation
- Metrics, analytics, or monitoring infrastructure
- Alembic migrations (add when first model is stable)
- Tests (add when first business logic is implemented)
