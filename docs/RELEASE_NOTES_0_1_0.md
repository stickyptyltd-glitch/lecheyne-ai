# Release v0.1.0

Highlights
- Ed25519 licensing with optional machine binding and HMAC fallback (env-gated)
- Release bundling script with checksums and marketing pack
- CI workflow for lint/format check and agent smoke tests
- Docs: Activation, Keys/Rotation, Packaging, Walkthrough, Security/IP, Git Workflow
- Marketing pack templates (one-pager, pitch deck)
- Contributor guide (AGENTS.md) tailored to ver 3 with architecture overview

Upgrade Notes
- New dependency: `cryptography`
- Licensing disabled by default; enable via `LICENSE_ENFORCE=true` and provide public key + license JSON
- CI badge configured for `stickyptyltd-glitch/domain_reseller`

Build/Release
```
cd versions/ver 3/domain_reseller
make release VERSION=0.1.0
```
Attach to GitHub release: wheel, sdist, checksums, release bundle tar, and link to docs/ACTIVATION.md
