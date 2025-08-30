# Activation & Licensing

This repository includes an optional, lightweight activation key check. It is disabled by default and can be enabled per deployment.

How it works
- Preferred: Ed25519 signatures (public-key verification)
- Legacy: HMAC-SHA256 (shared secret)
- Storage: `LICENSE_KEY` env var (JSON) or `LICENSE_FILE` path
- Enforcement: `LICENSE_ENFORCE=true` enables request-time checks

Environment
- Enable: `LICENSE_ENFORCE=true`
- Provide license JSON via `LICENSE_KEY` or `LICENSE_FILE`
- Ed25519 verify: set `LICENSE_PUBLIC_KEY` (PEM) or `LICENSE_PUBLIC_KEY_FILE` (fallback to `config/public_key.pem` if present)
- HMAC verify (legacy): set `LICENSE_SECRET`
- Machine bind (optional): `LICENSE_BIND_MACHINE=true` and `LICENSE_MACHINE_ID=your-node-id`

License format
```
{
  "alg": "ed25519",            // or "hmac-sha256"
  "name": "Acme",
  "company": "Acme Ltd",
  "expires": 1893456000,       // epoch seconds
  "machine": "dev-machine",    // optional
  "sig": "<base64 ed25519 signature or hex hmac>"
}
```

Generate keys and sign (Ed25519)
```
cd versions/ver 3/domain_reseller
python tools/license_tool.py gen-keys --out keys
python tools/license_tool.py sign --priv keys/ed25519_private.pem \
  --name "Acme" --company "Acme Ltd" --expires 1893456000 --machine dev-machine \
  --out license.json
python tools/license_tool.py verify --pub keys/ed25519_public.pem --license license.json
```
Runtime env
```
export LICENSE_ENFORCE=true
export LICENSE_PUBLIC_KEY_FILE=$(pwd)/keys/ed25519_public.pem
export LICENSE_KEY="$(cat license.json)"
```

Notes
- Distribute only the public key with deployments; keep private keys offline.
- Consider periodic revalidation, offline grace windows, and audit logs.
- See docs/SECURITY_AND_IP.md for anti-tampering measures.
