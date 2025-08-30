#!/usr/bin/env python3
"""
Open GitHub issues from a YAML spec using `gh` CLI.

Usage:
  cd versions/ver 3/domain_reseller
  python tools/open_issues.py --file docs/issues_0_1_1.yml --repo stickyptyltd-glitch/domain_reseller

Requires:
  - GitHub CLI: https://cli.github.com/
  - `gh auth login` with appropriate repo permissions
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--repo", required=True, help="ORG/REPO, e.g., stickyptyltd-glitch/domain_reseller")
    args = ap.parse_args()

    if yaml is None:
        print("PyYAML is required. Install with: pip install pyyaml", file=sys.stderr)
        sys.exit(2)

    spec_path = Path(args.file)
    data = yaml.safe_load(spec_path.read_text())
    for issue in data.get("issues", []):
        title = issue.get("title", "").strip()
        body = issue.get("body", "").strip()
        labels = issue.get("labels", [])
        if not title:
            continue
        cmd = [
            "gh",
            "issue",
            "create",
            "--repo",
            args.repo,
            "--title",
            title,
            "--body",
            body,
        ]
        if labels:
            cmd += ["--label", ",".join(labels)]
        run(cmd)


if __name__ == "__main__":
    main()

