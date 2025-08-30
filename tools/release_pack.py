#!/usr/bin/env python3
"""
Builds a release bundle: sdist+wheel, checksums, marketing pack, manifest.

Usage
  python tools/release_pack.py --version 0.1.0
"""

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import tarfile
import hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(ROOT, ".."))


def run(cmd, cwd=None):
    print("$", " ".join(cmd))
    subprocess.check_call(cmd, cwd=cwd)


def sha256sum(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, help="Version tag e.g. 0.1.0")
    args = ap.parse_args()

    dist_dir = os.path.join(PROJ, "dist")
    os.makedirs(dist_dir, exist_ok=True)

    # Build wheel + sdist
    run(["python", "setup.py", "sdist", "bdist_wheel"], cwd=PROJ)

    # Checksums
    artifacts = [os.path.join(dist_dir, f) for f in os.listdir(dist_dir) if os.path.isfile(os.path.join(dist_dir, f))]
    sums_path = os.path.join(dist_dir, "checksums.txt")
    with open(sums_path, "w", encoding="utf-8") as out:
        for p in artifacts:
            out.write(f"{sha256sum(p)}  {os.path.basename(p)}\n")

    # Collect marketing pack
    mk_src = os.path.join(PROJ, "docs", "MARKETING_PACK")
    stamp = dt.datetime.utcnow().strftime("%Y%m%d")
    tar_name = f"release_v{args.version}_{stamp}.tar.gz"
    tar_path = os.path.join(dist_dir, tar_name)

    with tarfile.open(tar_path, "w.gz") as tar:
        # include artifacts
        for p in artifacts + [sums_path]:
            tar.add(p, arcname=os.path.join("artifacts", os.path.basename(p)))
        # include docs/marketing pack
        if os.path.isdir(mk_src):
            tar.add(mk_src, arcname="marketing_pack")
        # include activation and packaging docs
        for rel in ["docs/ACTIVATION.md", "docs/SECURITY_AND_IP.md", "docs/PACKAGING.md", "docs/WALKTHROUGH.md"]:
            full = os.path.join(PROJ, rel)
            if os.path.exists(full):
                tar.add(full, arcname=rel)

    manifest = {
        "version": args.version,
        "created_utc": dt.datetime.utcnow().isoformat() + "Z",
        "artifacts": [os.path.basename(p) for p in artifacts],
        "bundle": os.path.basename(tar_path),
        "checksums": os.path.basename(sums_path),
    }
    with open(os.path.join(dist_dir, "release_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print("✓ Release bundle:", tar_path)


if __name__ == "__main__":
    main()

