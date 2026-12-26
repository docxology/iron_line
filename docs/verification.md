# Verification — iron_line

Run from a clean checkout with uv and Python 3.10–3.15:

```bash
uv lock --check
uv sync --locked --extra dev
uv run --no-sync python -m ruff check src tests scripts
uv run --no-sync python -m ruff format --check src tests scripts
uv run --no-sync python -m mypy src/iron_line
uv run --no-sync python -m pytest
```

| Surface | Verified by |
| --- | --- |
| Tests | `uv run --no-sync python -m pytest` (CI matrix 3.10–3.15) |
| Lint/format/types | Ruff and mypy steps in `.github/workflows/ci.yml` |
| Build reproducibility | `python -m build --no-isolation` and `scripts/check_build_reproducibility.py` |
| Figures | `tests/test_figures.py` and native PNG render check |
| Manuscript | `docs/manuscript/config.yaml` lists all seven existing placeholder-free sections |
| Versioning | `0.2.2` across `pyproject.toml`, `iron_line.__version__`, `CITATION.cff`, `CHANGELOG.md` |

## Expected results

All checks exit 0 and `check_compliance.py --root .` reports all required checks passed.
