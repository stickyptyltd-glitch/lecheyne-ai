# Deployment Guide (Consolidated)

This document consolidates deployment options for the ver 3 app.

## 0) Prerequisites
- Python 3.10+ or Docker/Compose
- Domain DNS pointing to your host (for TLS)
- Copy `.env.example` → `.env` and configure secrets

## 1) Gunicorn + systemd (single host)
- Create venv and install deps
- Migrate DB: `make db-upgrade`
- Use `docs/deploy/systemd/domain-reseller.service` as a template
- Put Nginx in front: `docs/deploy/nginx.sample.conf`

## 2) Docker
- Build: `docker build -t domain-reseller .`
- Run: `docker run -p 8000:8000 --env-file "versions/ver 3/domain_reseller/.env" domain-reseller`
- App health: `GET /healthz`, readiness: `GET /readyz`

## 3) Docker Compose (app + Postgres + Nginx)
- Copy `.env.compose.example` → `.env` under `versions/ver 3/domain_reseller/`
- Plain HTTP profile: `make compose-up-plain`
- TLS profile (Let’s Encrypt webroot):
  - `export SERVER_NAME=example.com CERTBOT_EMAIL=you@example.com`
  - `make compose-up-tls`
  - First certs: `make certbot-init`
  - Renew (cron-friendly): `make certbot-renew`
- GUI profile (Nginx Proxy Manager):
  - `docker compose -f docker-compose.yml --profile gui up -d`
  - Follow `docs/deploy/GUI.md`
- Healthchecks:
  - app uses `/readyz` (DB-aware)
  - nginx containers expose `/nginx-health`

## 4) Systemd helpers (optional)
- Compose stack: `docs/deploy/systemd/domain-reseller-compose.service`
- Daily DB backup: `.service` + `.timer`
- Twice-daily cert renew: `.service` + `.timer`

## 5) Licensing (optional)
- Preferred: Ed25519 public-key verification
- Enable: `LICENSE_ENFORCE=true` and provide public key + license JSON
- See `docs/ACTIVATION.md` and `docs/KEYS.md`

## 6) Operations
- Backups: `./tools/pg_backup.sh` (writes to `backups/`)
- Restore: `./tools/pg_restore.sh backups/<file>.sql.gz`
- Logs: `docker logs -f domain_reseller_app` and nginx containers
- Monitoring:
  - Prometheus metrics at `/metrics` (set `PROMETHEUS_MULTIPROC_DIR` for multi-worker gunicorn)
  - Sentry via `SENTRY_DSN` with optional `SENTRY_TRACES_SAMPLE_RATE`/`SENTRY_PROFILES_SAMPLE_RATE`
  - Gunicorn tuning via env:
    - `GUNICORN_WORKERS`, `GUNICORN_THREADS`, `GUNICORN_TIMEOUT`, `GUNICORN_BIND`, `GUNICORN_APP`
  - Prometheus scrape config examples: `docs/deploy/PROMETHEUS_SCRAPE.md`

## 7) Troubleshooting
- 502/504: check app health (`/readyz`), gunicorn workers, DB availability
- TLS failures: confirm DNS, ports 80/443, and `certbot-init` completion
- Permissions: ensure volumes writable by containers
- CI lint/tests: replicate with `make format && make lint && make test-py`
