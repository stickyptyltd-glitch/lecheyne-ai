# Security, IP Protection & Anti-Tampering

Goals
- Protect proprietary logic, trained heuristics, and packaged assets.

Practical measures
- License gates: enable `LICENSE_ENFORCE` (see docs/ACTIVATION.md)
- Integrity: publish release checksums and verify on startup when feasible
- Obfuscation: use a Python obfuscator for distributed builds (accept trade-offs)
- Secrets: never commit secrets; use `.env` and secret stores
- Feature flags: disable scraping/outreach in unlicensed environments
- Watermarking: embed build IDs in generated site packs; log bundle hashes
- EULA: include terms restricting reverse engineering and redistribution

Release hygiene
- Signed tags and releases on GitHub
- CI builds produce artifacts and checksums
- Nightly dependency updates with vulnerability scanning (e.g., pip-audit)

Incident response
- Rotate keys; revoke compromised licenses
- Ship patched builds with new bundle IDs and invalidation windows
