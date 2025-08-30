# GitHub Version Control Workflow

Branches
- `main`: stable, release-ready
- `feat/*`, `fix/*`, `chore/*`: short-lived branches

Open a PR
- Rebase on latest `main`
- Include description, scope, test plan, screenshots (UI)
- Reference issues via `Fixes #123`

Commits
- Conventional-ish prefixes: `core: ...`, `ui: ...`, `sitebuilder: ...`, `docs: ...`
- Keep changes focused and small

Releases
- Tag: `vX.Y.Z`
- Generate changelog from PR titles
- Attach artifacts (marketing pack, checksums)

CI
- GitHub Actions runs lint, format check, and `python test_agents.py`
