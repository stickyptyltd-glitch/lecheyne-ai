#!/usr/bin/env bash
set -euo pipefail

# 1) venv
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
  echo "✅ venv created"
fi

# 2) deps
. .venv/bin/activate
pip install --upgrade pip wheel setuptools
pip install -r requirements.txt
if [ -f requirements-dev.txt ]; then
  pip install -r requirements-dev.txt
fi

# 3) env
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  echo "✅ .env created from .env.example"
fi

# 4) db (migrations)
export FLASK_APP=run.py
export FLASK_ENV=development
if [ ! -d "migrations" ]; then
  flask db init || true
fi
flask db migrate -m "init" || true
flask db upgrade

# 5) run
echo "🚀 starting server at http://127.0.0.1:5000"
python run.py
