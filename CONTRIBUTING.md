# Contributing to Iron Line

Thanks for helping improve `iron_line`, a small typed Python tool for comparing
recorded recovery exercises with a declared scenario, its targets, and required
outcomes. Read [AGENTS.md](AGENTS.md), [README.md](README.md), and
[docs/repository-standard.md](docs/repository-standard.md) before changing
semantics or documentation.

## Development setup

The package targets Python 3.10–3.15, has no runtime dependencies, and uses
only the Python standard library plus sibling-module imports inside
`src/iron_line/`.

```bash
git clone https://github.com/docxology/iron_line.git
cd iron_line
uv sync --locked --extra dev
```

Alternatively, create a virtual environment and install the development extra
with `python -m pip install -e ".[dev]"`. Use Python 3.11+ for the offline
repository-standard scripts, which use PyYAML (a development-only dependency)
and `tomllib`; CI runs them on Python 3.14 while the native test matrix covers
Python 3.10–3.15. The package itself has no runtime dependencies.

## Making a change

1. Read [AGENTS.md](AGENTS.md) and the documentation listed in
   [docs/documentation-index.md](docs/documentation-index.md).
2. Create a focused branch from `main`.
3. Keep one evaluator in `src/iron_line/core.py`; CLI, figures, archive,
   replay, and envelope code project that evaluator. Retain every input row and
   contrary episode, never infer missing values as zero or success, and never
   add a readiness or recovery-success aggregate.
4. Behavior, archive, schema, or evaluator changes require intentional
   version, policy, registry, and consumer-visible test updates. Update
   `CHANGELOG.md`, `CITATION.cff`, `pyproject.toml`, package `__version__`,
   and `data/manuscript_claim_ledger.json` with the same change when claims or
   source inputs change.
5. Regenerate derived artifacts instead of editing them by hand:

   ```bash
   uv run --no-sync python scripts/build_api_docs.py --write
   uv run --no-sync python scripts/render_manuscript.py --root . --formats md,html
   ```

6. Run the local checks from [docs/verification.md](docs/verification.md):

   ```bash
   uv run --no-sync python -m ruff check src tests scripts
   uv run --no-sync python -m ruff format --check src tests scripts
   uv run --no-sync python -m mypy src/iron_line
   uv run --no-sync python -m pytest
   uv run --no-sync python scripts/check_versioning.py --root .
   uv run --no-sync python scripts/build_api_docs.py --check
   uv run --no-sync python scripts/render_manuscript.py --root . --check
   uv run --no-sync python scripts/check_compliance.py --root .
   ```

7. Open a pull request stating the problem, the change, and the validation
   evidence (commands and results). Required CI checks must pass on the exact
   candidate commit; do not bypass failing gates or skip real-renderer tests.

## Tests and figures

Tests live under `tests/` and use real files, the bundled synthetic declaration,
or crafted temporary fixtures; conformance-critical behavior is not mocked.
Coverage is branch-inclusive and must remain at least 90%. Figure tests require
real `rsvg-convert` from librsvg (`brew install librsvg` or
`apt-get install librsvg2-bin`) for rasterization checks; keep real-renderer
gates in CI. Do not fabricate reports, receipts, images, or provenance.

## Versioning and releases

The planned software version is `2026.12.29`, aligned across `pyproject.toml`,
`src/iron_line/__init__.py` (`__version__`), `CITATION.cff`, and the latest
numbered `CHANGELOG.md` heading. The `[Unreleased]` section is for pending work.

Software release v0.2.2 is dated December 24, 2026 and has no assigned DOI. The
December 10, 2026 working-paper edition DOI `10.5281/zenodo.25069693` and the
series concept DOI `10.5281/zenodo.25069692` identify software 0.2.1; never
attribute the edition DOI to 0.2.2 or invent a new DOI. For a release, add
`docs/releases/v<version>.md`, run the full check set, and tag only with
maintainer authorization. Never move or delete tags, DOIs, or genuine historical
release bytes; public releases, Zenodo deposits, and PyPI publications require
explicit maintainer authorization.

## Disclosure and conduct

Do not commit secrets, private source revisions, private paths, native reports,
receipts, restricted references, or fabricated qualification evidence. Keep
source authorship distinct from exercised gates. Be precise, kind, and
evidence-driven in reviews and issues, and cite file paths and reproducible
commands.
