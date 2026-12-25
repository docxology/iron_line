# TODO

## Active — issue #9 candidate 0.2.2 (2026-12-24)

- [ ] Regenerate `uv.lock` after the pinned `setuptools==84.2.1` and 0.2.2
  metadata changes (`uv lock`, then `uv lock --check`).
- [ ] Run the native source gates, real-renderer figure tests, reproducibility
  check, independent wheel/sdist consumers and wheel typing check recorded in
  `docs/publication.md`.
- [ ] Refresh local `output/figures` PNG/provenance artifacts and rendered
  manuscript under the separate custody workflow.
- [ ] Complete owner-authorized release review, tag/GitHub release staging and
  manual Zenodo handling; 0.2.2 has no assigned DOI and these source edits
  publish nothing.

Packaging and figure surfaces now carry SHA-pinned GitHub Actions, locked uv
sync, `python -m build --no-isolation`, a wheel/sdist reproducibility check,
PEP 561 `py.typed` with a wheel typing check, no-skip real-renderer figure
tests, tracked clean-checkout manuscript SVG plates, stale raster cleanup,
archive declaration/intake correspondence, reconciled Line Set binding fields
and corrected claim-ledger attribution.

## History — Workflowz review — 2026-11-10

Coverage note: no concrete source-grounded improvement survived this bounded review. Project guidance, README, packaging/runtime pins, and all nine supplied source/test excerpts were inspected, but core.py, figures.py, and test_recovery.py were truncated and the remaining repository files were not supplied. No keyword-only mock/fallback/TODO issue was inferred. Re-review on a concrete failure or source change.
