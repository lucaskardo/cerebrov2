# Scope Guard — Gotchas

Patterns to avoid based on real failures in this project.

---

## G001: No virtual environment in project root
**Gotcha:** `requirements.txt` exists but no venv. `python` command not found on macOS (only `python3`). Dependencies must be installed via `pip3 install -r requirements.txt` into the system Python.
**Fix:** Use `python3` and `pip3` explicitly. Verify with `which python3` before running scripts.

## G002: psycopg not installed by default
**Gotcha:** `psycopg[binary]` is in requirements.txt but not pre-installed. `import psycopg` fails on a fresh run until `pip3 install -r requirements.txt` is run.
**Fix:** Always run `pip3 install -r requirements.txt` before any Python execution in a new session.

## G003: Import `app.models` before create_all
**Gotcha:** `Base.metadata.create_all(bind=engine)` creates 0 tables if model modules haven't been imported yet. SQLAlchemy only knows about models that have been imported.
**Fix:** `import app.models` (or import each model module) before calling `create_all`.
