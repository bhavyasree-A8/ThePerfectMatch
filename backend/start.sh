#!/usr/bin/env bash
set -euo pipefail

# Run idempotent schema migrations and seed curated demo jobs before serving HTTP traffic.
alembic upgrade head
python -m app.services.job_seed
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
