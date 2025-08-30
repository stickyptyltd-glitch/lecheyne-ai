# Walkthrough (Setup → Pipeline)

1) Create env and install
```
make venv
make install-dev
cp .env.example .env
```

2) Optional: enable license enforcement (see docs/ACTIVATION.md)
```
export LICENSE_ENFORCE=false
```

3) Initialize DB (first run)
```
make db-init db-migrate db-upgrade
```

4) Run locally
```
make run
```
Visit http://127.0.0.1:5000

5) Agent smoke tests
```
python test_agents.py
```

6) Pipeline UI
- Navigate to `/agents/pipeline`
- Set niche/budget and run
- Results at `/agents/results/<session_id>`

Troubleshooting
- Missing deps: run `make install-dev`
- DB reset: `make reset-db` then re-run migrations
