"""
Lightweight activation key verification (optional, env-gated).

Supported algorithms
- ed25519 (preferred): VERIFY with public key (LICENSE_PUBLIC_KEY or *_FILE)
- hmac-sha256 (legacy): VERIFY with shared secret (LICENSE_SECRET)

See docs/ACTIVATION.md for key management and signing flows.
"""

from __future__ import annotations
import os
import json
import time
import hmac
import hashlib
from typing import Tuple, Optional

from base64 import b64decode

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
except Exception:  # cryptography optional; only needed for ed25519
    Ed25519PublicKey = None  # type: ignore
    serialization = None  # type: ignore


def _load_license_string() -> Optional[str]:
    lic = os.getenv("LICENSE_KEY")
    if lic:
        return lic.strip()
    path = os.getenv("LICENSE_FILE")
    if path and os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            return None
    return None


def _machine_id() -> str:
    # Non-unique placeholder. In production use hardware fingerprinting.
    return os.getenv("LICENSE_MACHINE_ID", "dev-machine")


def parse_license(license_str: str) -> Optional[dict]:
    try:
        return json.loads(license_str)
    except Exception:
        return None


def _canonical_payload(name: str, company: str, expires: int, machine: str) -> bytes:
    payload = {"name": name, "company": company, "expires": int(expires), "machine": machine}
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _load_public_key() -> Optional["Ed25519PublicKey"]:  # type: ignore[name-defined]
    pem = os.getenv("LICENSE_PUBLIC_KEY")
    path = os.getenv("LICENSE_PUBLIC_KEY_FILE")
    if not pem and path and os.path.exists(path):
        try:
            with open(path, "rb") as f:
                pem = f.read().decode("utf-8")
        except Exception:
            pem = None
    if not pem:
        # Fallback: repo default config/public_key.pem relative to project root
        try:
            here = os.path.abspath(os.path.dirname(__file__))
            proj_root = os.path.dirname(os.path.dirname(here))  # from app/core -> app -> project
            default_path = os.path.join(proj_root, "config", "public_key.pem")
            if os.path.exists(default_path):
                with open(default_path, "rb") as f:
                    pem = f.read().decode("utf-8")
        except Exception:
            pem = None
    if not pem or Ed25519PublicKey is None or serialization is None:
        return None
    try:
        return serialization.load_pem_public_key(pem.encode("utf-8"))  # type: ignore[arg-type]
    except Exception:
        return None


def verify_license(data: dict) -> Tuple[bool, str]:
    try:
        name = str(data.get("name", "")).strip()
        company = str(data.get("company", "")).strip()
        expires = int(data.get("expires", 0))  # epoch seconds
        machine = str(data.get("machine", "")).strip()
        sig = str(data.get("sig", "")).strip()

        if not name or not company or not sig or not expires:
            return False, "missing fields"

        if expires < int(time.time()):
            return False, "license expired"

        # Optional machine binding
        bind_machine = os.getenv("LICENSE_BIND_MACHINE", "false").lower() == "true"
        if bind_machine:
            if not machine or machine != _machine_id():
                return False, "machine mismatch"

        # Preferred: ed25519 if public key present or alg requests it
        alg = str(data.get("alg", "")).lower()

        pub = _load_public_key()
        if pub is not None and (alg == "ed25519" or "sig_b64" in data or (sig and len(sig) > 0 and alg != "hmac-sha256")):
            raw_sig_b64 = data.get("sig_b64") or data.get("sig")
            try:
                signature = b64decode(raw_sig_b64)
            except Exception:
                return False, "bad base64 signature"
            payload = _canonical_payload(name, company, expires, machine)
            try:
                pub.verify(signature, payload)
                return True, "ok (ed25519)"
            except Exception:
                return False, "signature invalid (ed25519)"

        # Legacy or fallback: HMAC-SHA256
        secret = os.getenv("LICENSE_SECRET")
        if secret:
            payload = f"{name}|{company}|{expires}|{machine}".encode("utf-8")
            expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, sig):
                return False, "signature invalid (hmac)"
            return True, "ok (hmac)"

        # No signature enforcement configured; pass basic checks
        return True, "validated (no signature configured)"
    except Exception as e:
        return False, f"error: {e}"


def ensure_license(app) -> None:
    """Attach a before_request check if LICENSE_ENFORCE=true.

    Cache the result on first request to minimize overhead.
    """
    from flask import abort

    enforce = os.getenv("LICENSE_ENFORCE", "false").lower() == "true"
    if not enforce:
        return

    cache = {"checked": False, "ok": False, "msg": "not checked"}

    @app.before_request
    def _check_license():  # type: ignore[misc]
        if cache["checked"]:
            if not cache["ok"]:
                abort(403, description=f"License invalid: {cache['msg']}")
            return

        lic_str = _load_license_string()
        if not lic_str:
            cache.update(checked=True, ok=False, msg="no license provided")
            abort(403, description="License invalid: no license provided")
            return
        data = parse_license(lic_str)
        if not data:
            cache.update(checked=True, ok=False, msg="bad license format")
            abort(403, description="License invalid: bad format")
            return
        ok, msg = verify_license(data)
        cache.update(checked=True, ok=ok, msg=msg)
        if not ok:
            abort(403, description=f"License invalid: {msg}")
