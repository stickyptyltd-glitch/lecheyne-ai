# Licensing Keys & Rotation

Preferred algorithm: Ed25519 (public-key verification). Keep private keys offline.

Public key location
- Deployments: set via env `LICENSE_PUBLIC_KEY` or `LICENSE_PUBLIC_KEY_FILE`
- Repo (optional default): `versions/ver 3/domain_reseller/config/public_key.pem`

Generate keys
```
cd versions/ver 3/domain_reseller
python tools/license_tool.py gen-keys --out keys
```

Rotate public key (GitHub workflow)
- Use workflow: `.github/workflows/keys-rotation.yml` (manual trigger)
- Provide new PEM via input; the workflow updates `config/public_key.pem` and commits

Sign licenses
```
python tools/license_tool.py sign --priv keys/ed25519_private.pem \
  --name "Acme" --company "Acme Ltd" --expires 1893456000 --machine dev-machine \
  --out license.json
```

Verify locally
```
python tools/license_tool.py verify --pub keys/ed25519_public.pem --license license.json
```
