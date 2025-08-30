# Packaging & Release

Build
- Ensure clean tree; run `make format && make lint && python test_agents.py`
- Build wheel/sdist
```
python setup.py sdist bdist_wheel
```

Checksums
```
sha256sum dist/* > dist/checksums.txt
```

License enforcement
- Decide enforcement level; set `LICENSE_ENFORCE=true` in production envs
- Provide customer license JSON and instructions (see docs/ACTIVATION.md)

Release on GitHub
- Create tag `vX.Y.Z`
- Attach artifacts: wheel, sdist, `dist/checksums.txt`, Marketing Pack
- Note changes, compatibility, and activation instructions

Post-release
- Monitor issues; rotate `LICENSE_SECRET` if needed; publish advisories in case of compromise
