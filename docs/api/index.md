# API index — Iron Line

The maintained interface index is [`README.md`](README.md) in this directory
(with signatures in [`../api.md`](../api.md) and record shapes in
[`../schema.md`](../schema.md)).

| Interface | Implementation |
| --- | --- |
| Package exports (typed declarations, enums, comparison/custody functions, requirements tuple, binding descriptor) | `src/iron_line/__init__.py` |
| Intake, validation, comparison, canonical JSON, archive replay, common envelope | `src/iron_line/core.py` |
| CLI (`iron-line` / `python -m iron_line`: report, archive, replay, envelope) | `src/iron_line/cli.py`, `src/iron_line/__main__.py` |
| Figure generation | `src/iron_line/figures.py` |

Example CLI use:

```bash
iron-line report data/examples/recovery.json --as-of 2026-10-20
iron-line archive data/examples/recovery.json --as-of 2026-10-20 --output iron-archive.json
iron-line replay iron-archive.json
```
