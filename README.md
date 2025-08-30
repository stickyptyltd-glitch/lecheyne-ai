# Lecheyne AI - Domain Investment Platform

[![CI](https://github.com/stickyptyltd/lecheyne-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/stickyptyltd/lecheyne-ai/actions/workflows/ci.yml)

This project automates:
- Hunting expired/cheap domains with backlinks
- Valuation projections based on live market metrics
- Auto-rebuilding simple monetized sites (affiliate, lead-gen, SaaS shells, etc.)
- Profit projection dashboard
- Export-ready sales packs for Flippa

---

## Quick Start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
python run.py

## Docs
- Activation & Licensing: `docs/ACTIVATION.md`
- Keys & Rotation: `docs/KEYS.md`
- Packaging & Release: `docs/PACKAGING.md`
- Walkthrough: `docs/WALKTHROUGH.md`
- Git Workflow: `docs/GIT_WORKFLOW.md`
- Security & IP Protection: `docs/SECURITY_AND_IP.md`
- Marketing Pack: `docs/MARKETING_PACK/`
 - Changelog: `CHANGELOG.md`
 - 0.1.1 Issues Plan: `docs/ISSUES_0_1_1.md`
 - Contributing: `../../../CONTRIBUTING.md`

## Deployment
- Docker (production):
  - Build: `docker build -t lecheyne-ai .`
  - Run: `docker run -p 8000:8000 --env-file "versions/ver 3/domain_reseller/.env" lecheyne-ai`
- Docker Compose (app + Postgres + Nginx):
  - Copy `.env.compose.example` to `.env` (in `versions/ver 3/domain_reseller/`)
  - Plain HTTP: `make compose-up-plain` (uses `docs/deploy/nginx.container.conf`)
  - TLS profile: set `SERVER_NAME` and optionally `LETSENCRYPT_PATH`, then `make compose-up-tls`
  - Migrations (compose): `make compose-migrate`
  - Obtain certs (TLS): set `SERVER_NAME` and `CERTBOT_EMAIL`, then `make certbot-init`
  - Renew certs: `make certbot-renew`
  - Optional GUI (Nginx Proxy Manager): `docker compose -f docker-compose.yml --profile gui up -d` then visit `http://<host>:81` (default login admin@example.com / changeme)
  - Health endpoint: `GET /healthz` (used by container healthcheck)
  - DB backup: `./tools/pg_backup.sh` → writes to `backups/`
  - DB restore: `./tools/pg_restore.sh backups/<file>.sql.gz`
  - Cron-friendly cert renew: `./tools/certbot_renew.sh`
- Nginx on host: see `docs/deploy/nginx.sample.conf`
- systemd unit (gunicorn): `docs/deploy/systemd/domain-reseller.service`
 - Reverse proxy GUI (NPM): `docs/deploy/GUI.md`
 - Consolidated guide: `docs/deploy/DEPLOY.md`

## Roadmap
- Open issues for 0.1.1 from YAML with GitHub CLI:
```
cd versions/ver 3/domain_reseller
pip install pyyaml
python tools/open_issues.py --file docs/issues_0_1_1.yml --repo stickyptyltd/lecheyne-ai
```
- Sync labels from YAML (via GH CLI or workflow):
```
cd versions/ver 3/domain_reseller
pip install pyyaml
python tools/sync_labels.py --repo stickyptyltd/lecheyne-ai
```
Or trigger the "Labels Sync" workflow (runs on changes to `.github/labels.yml`).

## Changelog Helper
Append a bullet to `## [Unreleased]`:
```
cd versions/ver 3/domain_reseller
make changelog MESSAGE="feat: add periodic license revalidation"
```

## CI Status
- GitHub Actions workflow: `.github/workflows/ci.yml`
- CI badge is configured for `stickyptyltd/lecheyne-ai`.

## Releases
From `versions/ver 3/domain_reseller/`:
```
make release VERSION=X.Y.Z
```
Then tag and push:
```
git tag vX.Y.Z
git push --tags
```
On GitHub, create a release for tag `vX.Y.Z` and attach artifacts under `dist/` (wheel, sdist, checksums, release bundle). Include activation instructions from `docs/ACTIVATION.md`.
