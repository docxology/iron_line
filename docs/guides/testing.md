# Testing

Tests live under `tests/` and run with:

```bash
uv run --no-sync python -m pytest
```

CI in `.github/workflows/` invokes the test suite. Keep tests deterministic,
offline, and based on real files or crafted temporary fixtures.
