# E-Commerce Backend

FastAPI backend with PostgreSQL, async SQLAlchemy, JWT auth, and Razorpay payments.

## Setup

1. Install [uv](https://docs.astral.sh/uv/) and PostgreSQL 13+.

2. Copy environment file and edit values:

   ```bash
   cp .env.example .env
   ```

3. Install dependencies:

   ```bash
   uv sync --all-extras
   ```

4. Run migrations (sync URL uses `psycopg2` from the same `DATABASE_URL`):

   ```bash
   uv run alembic upgrade head
   ```

5. Start the API:

   ```bash
   uv run uvicorn app.main:app --reload
   ```

Open `http://127.0.0.1:8000/docs` for interactive API documentation.

## Tests

```bash
uv run pytest
```

Integration tests (auth, etc.) run when `RUN_INTEGRATION_TESTS=1` is set and a database is available.

## Project layout

See `plan.md` for the full schema and endpoint list. Code is organized under `app/` with `core`, `models`, `schemas`, `services`, `apis`, and `utils`.
