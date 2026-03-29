# Architecture Rules

## Layer Ownership

- **CEREBRO** owns: knowledge, reasoning, context selection, brief generation, and learning.
- **Content tool** owns: draft generation only.

## Boundaries

- Do not put business logic in `app/adapters/content_tool.py`. It is an adapter, not a service.
- Do not introduce publishing, analytics, traffic, or conversion logic into MVP1.
- Keep the intelligence layer and execution layer separate at all times.
