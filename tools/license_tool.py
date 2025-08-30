#!/usr/bin/env python3
"""
License tool: generate ed25519 keys, sign licenses, verify locally.

Usage examples
  python tools/license_tool.py gen-keys --out keys
  python tools/license_tool.py sign --priv keys/ed25519_private.pem \
      --name "Acme" --company "Acme Ltd" --expires 1893456000 --machine dev-machine
  python tools/license_tool.py verify --pub keys/ed25519_public.pem --license license.json
"""

import argparse
import json
import os
from base64 import b64encode

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives import serialization


def canonical_payload(name: str, company: str, expires: int, machine: str) -> bytes:
    payload = {"name": name, "company": company, "expires": int(expires), "machine": machine}
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def cmd_gen_keys(args: argparse.Namespace) -> None:
    os.makedirs(args.out, exist_ok=True)
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()

    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    with open(os.path.join(args.out, "ed25519_private.pem"), "wb") as f:
        f.write(priv_pem)
    with open(os.path.join(args.out, "ed25519_public.pem"), "wb") as f:
        f.write(pub_pem)
    print(f"✓ Wrote keys to {args.out}")


def cmd_sign(args: argparse.Namespace) -> None:
    with open(args.priv, "rb") as f:
        priv = serialization.load_pem_private_key(f.read(), password=None)
    if not isinstance(priv, Ed25519PrivateKey):
        raise SystemExit("Private key must be ed25519")
    payload = canonical_payload(args.name, args.company, args.expires, args.machine or "")
    sig = priv.sign(payload)
    lic = {
        "alg": "ed25519",
        "name": args.name,
        "company": args.company,
        "expires": int(args.expires),
        "machine": args.machine or "",
        "sig": b64encode(sig).decode("utf-8"),
    }
    out = args.out or "license.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(lic, f, indent=2, sort_keys=True)
    print(f"✓ Wrote license to {out}")


def cmd_verify(args: argparse.Namespace) -> None:
    with open(args.pub, "rb") as f:
        pub = serialization.load_pem_public_key(f.read())
    if not isinstance(pub, Ed25519PublicKey):
        raise SystemExit("Public key must be ed25519")
    with open(args.license, "r", encoding="utf-8") as f:
        data = json.load(f)
    sig_b64 = data.get("sig") or data.get("sig_b64")
    if not sig_b64:
        raise SystemExit("No signature in license")
    import base64

    sig = base64.b64decode(sig_b64)
    payload = canonical_payload(data.get("name", ""), data.get("company", ""), data.get("expires", 0), data.get("machine", ""))
    try:
        pub.verify(sig, payload)
        print("✓ License signature valid (ed25519)")
    except Exception as e:
        raise SystemExit(f"Signature invalid: {e}")


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("gen-keys")
    g.add_argument("--out", default="keys")
    g.set_defaults(func=cmd_gen_keys)

    s = sub.add_parser("sign")
    s.add_argument("--priv", required=True)
    s.add_argument("--name", required=True)
    s.add_argument("--company", required=True)
    s.add_argument("--expires", type=int, required=True)
    s.add_argument("--machine", default="")
    s.add_argument("--out", default="license.json")
    s.set_defaults(func=cmd_sign)

    v = sub.add_parser("verify")
    v.add_argument("--pub", required=True)
    v.add_argument("--license", required=True)
    v.set_defaults(func=cmd_verify)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

