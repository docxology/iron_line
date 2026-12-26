# TODO

## Status — v0.2.2 released (2026-12-25)

v0.2.2 is published: the `v0.2.2` Git tag is present at commit
`d638fe4759cf836cfc1c828d6f1199dd69ac035f`, and
[docs/publication.md](docs/publication.md#source-and-release-history) records the
GitHub release on December 25, 2026 at 04:23:44 UTC with 13 uploaded assets.
The release note is dated 2026-12-24. v0.2.2 has no assigned DOI; the December
10, 2026 working-paper edition DOI `10.5281/zenodo.25069693` remains attached to
software 0.2.1 and is not attributed to 0.2.2.

The issue #9 candidate checklist is no longer active:

- [x] Refresh `uv.lock` after the pinned `setuptools==84.2.1` and 0.2.2
  metadata changes (`uv lock --check` passes).
- [x] Land the packaging and figure work recorded in `CHANGELOG.md` for 0.2.2:
  SHA-pinned GitHub Actions, locked uv sync, `python -m build --no-isolation`,
  wheel/sdist reproducibility check, PEP 561 `py.typed` with a wheel typing
  check, no-skip real-renderer figure tests, tracked clean-checkout manuscript
  SVG plates, stale raster cleanup, archive declaration/intake correspondence,
  reconciled Line Set binding fields, and corrected claim-ledger attribution.
- [x] Complete release review, tag, GitHub release publication, and DOI handling
  recorded in [docs/publication.md](docs/publication.md) and
  [docs/releases/v0.2.2.md](docs/releases/v0.2.2.md); no new DOI is assigned and
  no Zenodo deposit is claimed for 0.2.2.
- [ ] Local-only publication preparation artifacts (`output/figures`
  PNG/provenance and the rendered manuscript) remain untracked and must be
  regenerated under the separate custody workflow; they are not part of the
  release tag.

Repository-standard documentation added after the release is tracked under
`CHANGELOG.md` `[Unreleased]`.

## History — Workflowz review — 2026-11-10

Coverage note: no concrete source-grounded improvement survived this bounded review. Project guidance, README, packaging/runtime pins, and all nine supplied source/test excerpts were inspected, but core.py, figures.py, and test_recovery.py were truncated and the remaining repository files were not supplied. No keyword-only mock/fallback/TODO issue was inferred. Re-review on a concrete failure or source change.
