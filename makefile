# -------- Domain Reseller Makefile --------
# Usage examples:
#   make venv
#   make install
#   make install-dev
#   make db-init db-migrate db-upgrade
#   make run
#   make reset-db

PY?=python3
VENV=.venv
PIP=$(VENV)/bin/pip
PYBIN=$(VENV)/bin/python
FLASK=$(VENV)/bin/flask
VERSION?=0.0.0-dev

export FLASK_APP=run.py
export FLASK_ENV=development
export PYTHONPATH=.

venv:
	$(PY) -m venv $(VENV)
	@echo "✅ venv created at $(VENV)"

install: venv
	$(PIP) install --upgrade pip wheel setuptools
	$(PIP) install -r requirements.txt
	@echo "✅ runtime deps installed"

install-dev: install
	@if [ -f requirements-dev.txt ]; then $(PIP) install -r requirements-dev.txt; fi
	@echo "✅ dev deps installed"

db-init:
	$(FLASK) db init || true
	@echo "✅ flask-migrate repo initialized (ok if it already existed)"

db-migrate:
	$(FLASK) db migrate -m "auto"
	@echo "✅ migration generated"

db-upgrade:
	$(FLASK) db upgrade
	@echo "✅ database upgraded"

run:
	$(PYBIN) run.py

reset-db:
	rm -f reseller.db
	rm -rf migrations
	@echo "⚠️  DB and migrations removed. Re-run make db-init db-migrate db-upgrade"

clean-pyc:
	find . -name "*.pyc" -delete -o -name "__pycache__" -type d -exec rm -rf {} +

format:
	@if [ -f $(VENV)/bin/black ]; then $(VENV)/bin/black app tools run.py; else echo "black not installed (make install-dev)"; fi

lint:
	@if [ -f $(VENV)/bin/flake8 ]; then $(VENV)/bin/flake8 app; else echo "flake8 not installed (make install-dev)"; fi

test: install-dev
	$(PYBIN) test_agents.py

test-py: install-dev
	@if [ -f $(VENV)/bin/pytest ]; then $(VENV)/bin/pytest -q; else echo "pytest not installed (make install-dev)"; fi

# Append a bullet to CHANGELOG.md under the [Unreleased] section
# Usage: make changelog MESSAGE="feat: add X"
changelog:
	@if [ -z "$(MESSAGE)" ]; then \
		echo "Provide MESSAGE=\"your change\"" >&2; exit 1; \
	fi
	@# Initialize CHANGELOG.md if missing
	@if [ ! -f CHANGELOG.md ]; then \
		echo "# Changelog" > CHANGELOG.md; \
		echo "" >> CHANGELOG.md; \
		echo "All notable changes to this project will be documented in this file." >> CHANGELOG.md; \
		echo "" >> CHANGELOG.md; \
		echo "The format is based on Keep a Changelog, and this project adheres to" >> CHANGELOG.md; \
		echo "Semantic Versioning." >> CHANGELOG.md; \
		echo "" >> CHANGELOG.md; \
		echo "## [Unreleased]" >> CHANGELOG.md; \
		echo "- ..." >> CHANGELOG.md; \
	fi
	@# Ensure Unreleased section exists (insert after title if missing)
	@if ! grep -q "^## \[Unreleased\]" CHANGELOG.md; then \
		awk 'NR==1{print; print ""; print "## [Unreleased]"; print "- ..."; next} {print}' CHANGELOG.md > CHANGELOG.md.tmp && mv CHANGELOG.md.tmp CHANGELOG.md; \
	fi
	@# Append bullet under Unreleased
	@awk -v msg="$(MESSAGE)" '
		BEGIN{in=0; done=0}
		/^## \[Unreleased\]/{print; in=1; next}
		in && /^## \[/{ if(!done){ print "- " msg; done=1 } in=0 }
		{print}
		END{ if(in && !done){ print "- " msg } }
	' CHANGELOG.md > CHANGELOG.md.tmp && mv CHANGELOG.md.tmp CHANGELOG.md && echo "✓ CHANGELOG updated"

release: install-dev
	@echo "\n==> Building release bundle for version $(VERSION)"
	$(PYBIN) tools/release_pack.py --version $(VERSION)
	@echo "\n✓ Release artifacts available under dist/"

# Docker Compose helpers (run from this directory)
compose-up-plain:
	docker compose -f docker-compose.yml --profile plain up -d --build

compose-up-tls:
	@echo "Using SERVER_NAME=$${SERVER_NAME:-example.com} and LETSENCRYPT_PATH=$${LETSENCRYPT_PATH:-/etc/letsencrypt}"
	docker compose -f docker-compose.yml --profile tls up -d --build nginx_tls app db

compose-down:
	docker compose -f docker-compose.yml down

compose-migrate:
	docker compose -f docker-compose.yml run --rm app flask db upgrade

# Certbot helpers (TLS profile)
certbot-init:
	@if [ -z "$$SERVER_NAME" ]; then echo "Set SERVER_NAME env (e.g., export SERVER_NAME=example.com)" >&2; exit 1; fi
	@if [ -z "$$CERTBOT_EMAIL" ]; then echo "Set CERTBOT_EMAIL env (e.g., export CERTBOT_EMAIL=you@example.com)" >&2; exit 1; fi
	docker compose -f docker-compose.yml run --rm certbot certonly --webroot -w /var/www/letsencrypt -d $$SERVER_NAME --agree-tos -m $$CERTBOT_EMAIL --non-interactive

certbot-renew:
	docker compose -f docker-compose.yml run --rm certbot renew --non-interactive --deploy-hook "nginx -s reload || true"

# Grafana helpers
grafana-import:
	@if [ -z "$(GRAFANA_URL)" ] || [ -z "$(GRAFANA_TOKEN)" ]; then \
		echo "Set GRAFANA_URL and GRAFANA_TOKEN env vars" >&2; exit 2; \
	fi
	$(PYBIN) tools/grafana_import.py --file docs/monitoring/grafana_dashboard.json
