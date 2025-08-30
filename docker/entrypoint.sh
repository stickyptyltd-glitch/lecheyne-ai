#!/bin/sh
set -e

# Activate virtualenv if present
if [ -f ".venv/bin/activate" ]; then
  . .venv/bin/activate
fi

# Export defaults
export FLASK_APP=${FLASK_APP:-run.py}
export FLASK_ENV=${FLASK_ENV:-production}

# Prometheus multiprocess dir (optional)
if [ -n "${PROMETHEUS_MULTIPROC_DIR:-}" ]; then
  mkdir -p "$PROMETHEUS_MULTIPROC_DIR"
  # Clean up previous metric shards to avoid stale data
  rm -f "$PROMETHEUS_MULTIPROC_DIR"/* 2>/dev/null || true
fi

echo "[entrypoint] Applying DB migrations (if configured)"
if command -v flask >/dev/null 2>&1; then
  flask db upgrade || echo "[entrypoint] Warning: flask db upgrade failed (continuing)"
else
  python -c "import sys; sys.exit(0)" || true
fi

# Build default gunicorn command from env if no args or placeholder
DEFAULT_CMD="gunicorn_default"
if [ $# -eq 0 ] || [ "$1" = "$DEFAULT_CMD" ]; then
  WORKERS=${GUNICORN_WORKERS:-4}
  THREADS=${GUNICORN_THREADS:-2}
  TIMEOUT=${GUNICORN_TIMEOUT:-120}
  BIND=${GUNICORN_BIND:-0.0.0.0:8000}
  APP_MODULE=${GUNICORN_APP:-run:app}
  set -- gunicorn -w "$WORKERS" -k gthread --threads "$THREADS" --timeout "$TIMEOUT" -b "$BIND" "$APP_MODULE"
fi

echo "[entrypoint] Starting: $*"
exec "$@"
