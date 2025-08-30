#!/usr/bin/env python3
"""
Import a Grafana dashboard JSON via HTTP API.

Env/Args:
  GRAFANA_URL      (e.g., http://localhost:3000)
  GRAFANA_TOKEN    (API token with Dashboard write perms)
  --file           path to dashboard JSON (default: docs/monitoring/grafana_dashboard.json)
  --folder-id      Grafana folderId (default: 0)
  --overwrite      overwrite existing (default: true)

Usage:
  cd versions/ver 3/domain_reseller
  python tools/grafana_import.py --file docs/monitoring/grafana_dashboard.json
"""

import argparse
import json
import os
import sys
import urllib.request


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="docs/monitoring/grafana_dashboard.json")
    ap.add_argument("--folder-id", type=int, default=0)
    ap.add_argument("--overwrite", action="store_true", default=True)
    args = ap.parse_args()

    base = os.environ.get("GRAFANA_URL")
    token = os.environ.get("GRAFANA_TOKEN")
    if not base or not token:
        print("Set GRAFANA_URL and GRAFANA_TOKEN env vars", file=sys.stderr)
        sys.exit(2)

    data = json.loads(open(args.file, "r", encoding="utf-8").read())
    payload = {
        "dashboard": data,
        "folderId": args.folder_id,
        "overwrite": args.overwrite,
    }
    url = base.rstrip("/") + "/api/dashboards/db"
    req = urllib.request.Request(url, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    body = json.dumps(payload).encode("utf-8")
    with urllib.request.urlopen(req, body) as resp:
        out = resp.read().decode("utf-8")
        print(out)


if __name__ == "__main__":
    main()

