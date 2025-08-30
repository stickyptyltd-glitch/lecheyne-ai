#!/usr/bin/env bash
set -euo pipefail
# Renew Let's Encrypt certs using the `certbot` service and reload nginx
# Usage (from versions/ver 3/domain_reseller):
#   ./tools/certbot_renew.sh

docker compose -f docker-compose.yml run --rm certbot renew --non-interactive --deploy-hook "nginx -s reload || true"
echo "[✓] Renewal attempted; check logs for details"

