# Scope Control Rules

- Prefer the smallest vertical slice that satisfies the request.
- Do not add Docker, Alembic, auth, tests, dashboards, or extra endpoints unless explicitly requested.
- Do not introduce abstractions that are not required by the current task.
- Do not create entities, modules, or files outside the scope of the current request.
- When asked for a scoped change, touch the minimum necessary files.
