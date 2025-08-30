#!/usr/bin/env python3
"""
Sync repository labels from .github/labels.yml using GitHub CLI.

Usage:
  python tools/sync_labels.py --repo stickyptyltd-glitch/domain_reseller

Requires:
  - gh CLI authenticated: `gh auth login`
  - PyYAML: `pip install pyyaml`
"""

import argparse
import subprocess
import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except Exception:
    yaml = None


def run(cmd):
    print("$", " ".join(cmd))
    subprocess.check_call(cmd)


def upsert_label(repo: str, name: str, color: str, description: str) -> None:
    # Try edit; if fails, create
    edit_cmd = [
        "gh", "label", "edit", name,
        "--repo", repo,
        "--color", color,
        "--description", description or "",
    ]
    create_cmd = [
        "gh", "label", "create", name,
        "--repo", repo,
        "--color", color,
        "--description", description or "",
    ]
    try:
        run(edit_cmd)
    except subprocess.CalledProcessError:
        run(create_cmd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="ORG/REPO")
    ap.add_argument("--file", default=".github/labels.yml")
    args = ap.parse_args()

    if yaml is None:
        print("PyYAML is required. Install with: pip install pyyaml", file=sys.stderr)
        sys.exit(2)

    spec = Path(args.file)
    data = yaml.safe_load(spec.read_text())
    for item in data:
        name = item.get("name")
        color = (item.get("color") or "ededed").lstrip("#")
        desc = item.get("description") or ""
        if not name:
            continue
        upsert_label(args.repo, name, color, desc)


if __name__ == "__main__":
    main()

