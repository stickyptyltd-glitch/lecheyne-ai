# 0.1.1 Issue Plan

Below are the proposed issues for v0.1.1 with acceptance criteria.

1) Tests: orchestrator edges & valuation corners
- Labels: tests, enhancement
- AC:
  - Pytest cases cover empty opportunities, max_batch=0/1, and error handling paths
  - Valuation handles extreme metrics (high spam, zero refs) without errors
  - All tests pass locally and in CI

2) CI: enforce CHANGELOG Unreleased entry
- Labels: ci, docs
- AC:
  - CI fails if `CHANGELOG.md` lacks an `[Unreleased]` section
  - Add guidance in `CHANGELOG.md` header

3) CI: coverage reporting
- Labels: ci, tests
- AC:
  - Pytest generates coverage; CI uploads XML artifact
  - Target: statement coverage ≥ 65% on `app/core/*`

4) Security: pip-audit required
- Labels: security, ci
- AC:
  - pip-audit fails CI on high severity issues
  - Document remediation workflow in `SECURITY_AND_IP.md`

5) UX: persist pipeline sessions
- Labels: enhancement, ux
- AC:
  - Store session metadata (niche, budget, timestamp, status) in DB
  - Dashboard lists last 10 runs with link to results

6) Docs: Walkthrough media
- Labels: docs, marketing
- AC:
  - Add 2–3 screenshots to `docs/WALKTHROUGH.md`
  - Link demo video in `docs/MARKETING_PACK/README.md`

7) Packaging: gh upload helper
- Labels: packaging, ci
- AC:
  - Makefile `upload` uses `gh release upload` to attach `dist/*`
  - Document usage in `PACKAGING.md`

8) Licensing: periodic revalidation
- Labels: licensing, security, enhancement
- AC:
  - Add optional periodic license recheck with grace window (e.g., 24h)
  - Configurable via env; documented in `ACTIVATION.md`
