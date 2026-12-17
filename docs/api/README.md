# Iron Line interfaces

Use the [Python API reference](../api.md) for signatures and validation
rules, the [schema guide](../schema.md) for accepted record shapes, and the
[standalone guide](../../STANDALONE.md) for CLI examples and exit status.

| Interface | Contract and implementation |
| --- | --- |
| Package imports | The [package root](../../src/iron_line/__init__.py) exposes typed declarations, native enums, the comparison and custody functions, the requirements tuple, and the binding descriptor. |
| Intake and comparison | [The native core](../../src/iron_line/core.py) parses and validates records, compares each episode with its declared scenario and explicit review date, and retains intake failures and contrary evidence. |
| Canonical JSON and archive replay | [The native core](../../src/iron_line/core.py) supplies strict parsing, canonical JSON and content digests. See the [archive guide](../archive.md) for the distinction between validating an archive and recomputing the native report during replay. |
| Common envelope | [The native core](../../src/iron_line/core.py) reproduces the complete report from its intake records and projects an independent JSON envelope with the complete report identity. |
| Local commands | The [CLI](../../src/iron_line/cli.py) exposes report, archive, replay and envelope through the installed command or `python -m iron_line`. |
| Figure generation | The [figure API](../../src/iron_line/figures.py) projects the same report into figures. The [publication runbook](../publication.md#figures) describes the real PNG renderer and local figure custody. |

Iron compares the supplied records. It does not fetch references,
authenticate observations, or grant permission. See the
[interpretation limits](../nonclaims.md).
