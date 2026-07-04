# Release Checklist — v0.1.0

Use this before tagging a real release. This is a checklist for a release
that's actually about to happen — not a record of one that already did.

- [x] All tests pass locally (`pytest tests/ -v`) — 22/22, verified 2026-07-04 in a clean checkout
- [ ] CI is green on `main` — pending: no push to a public remote has happened yet, so no CI run exists
- [x] `CHANGELOG.md` has a real, accurate entry for this version
- [x] `README.md` install/usage instructions verified against a clean checkout
- [x] No secrets, credentials, or synthetic-data mislabeling in the diff since the last release
- [ ] Version bumped in the appropriate file — no version-tracking file exists yet (no `pyproject.toml`); add one if this becomes a packaged distribution
- [ ] Tag created: `git tag v0.1.0 && git push --tags` — pending remote
- [ ] GitHub Release notes written, linking the real CHANGELOG entry — pending remote
