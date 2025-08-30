# What’s Next (0.1.1)

Focus areas (fast, high‑impact):

1) Testing & QA
- Add pytest harness and split tests into `tests/` with `test_*.py`
- Mock network for scraping/outreach; add valuation/risk edge cases

2) Packaging & Release
- Makefile `release` prints artifact paths; optional upload step (gh CLI)
- Add CHANGELOG gating in CI (require Unreleased section)

3) CI/CD
- Matrix test on 3.10/3.11/3.12
- Cache pip dirs; run `pip-audit` on requirements

4) Ops & Telemetry
- Add optional request/agent metrics (Prometheus) and error logging (Sentry)
- Health endpoint and simple readiness check

5) Docs & Onboarding
- Inline screenshots in Walkthrough; link demo video in Marketing Pack
- Add quickstart script to set up `.env` and run first pipeline

6) UX
- Persist pipeline sessions; show historical runs in dashboard
- Add CSV export of opportunities and results

7) Security & Licensing
- Public key rotation schedule; add CI check for key presence
- Optional periodic revalidation with grace window
