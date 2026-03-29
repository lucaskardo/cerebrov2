---
globs: ["app/**/*.py"]
---

# Python Backend Rules

- Use simple SQLAlchemy models. Avoid complex inheritance or mixin patterns unless explicitly requested.
- Keep files short and readable. One responsibility per file.
- Avoid helper abstractions and mixins unless explicitly requested.
- Prefer explicit imports over wildcard imports.
- Write production-minded but minimal code — no speculative generality.
