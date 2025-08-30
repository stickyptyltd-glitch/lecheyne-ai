#!/usr/bin/env python3
from pathlib import Path
import json
import argparse
from app.sitebuilder.builder import pack_flippa

ROOT = Path(__file__).resolve().parents[1]

def main():
    ap = argparse.ArgumentParser(description="Export Flippa pack for a domain")
    ap.add_argument("domain", help="example.com")
    ap.add_argument("--valuation", help="Path to valuation JSON", default=None)
    args = ap.parse_args()

    valuation = None
    if args.valuation:
        valuation = json.loads(Path(args.valuation).read_text(encoding="utf-8"))
    z = pack_flippa(args.domain, valuation=valuation)
    print(f"ZIP: {z}")

if __name__ == "__main__":
    main()
