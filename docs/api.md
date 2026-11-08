# Native API · 0.1.0

The root exports `__version__`, `IRON_REQUIREMENTS`, `registry_digest(registry=IRON_REQUIREMENTS)`, `Requirement`, all three public enums (`Outcome`, `Status`, `IntakeStatus`), and `LINE_SET_BINDING`. Every enum member starts `IRON_`; there are no unprefixed aliases. The binding descriptor's registry is the public tuple `IRON_REQUIREMENTS`; its digest callable accepts that tuple. `data/binding_declaration.json` is a separate ten-field LineEntry proposal with null position/stage. The family reader owns admission and positional assignment; the native package does not import it.

## Frozen records

- `Scenario(subject_id, scenario_id, disruption, restored_condition, procedure_ref, procedure_digest, environment_ref, environment_digest, max_restore_seconds, max_recovery_point_gap_seconds, required_outcomes, review_window_days, source_refs)`.
- `OutcomeResult(outcome_id, result: Outcome, source_refs)`.
- `Exercise(exercise_id, scenario_id, scenario_digest, procedure_digest, environment_ref, environment_digest, performed_on: datetime.date, restore_seconds, recovery_point_gap_seconds, outcomes, source_refs)`.
- `Declaration(subject_id, scenarios, exercises)`.
- `Requirement(requirement_id, rule)` identifies actual comparison/retention policy, not coverage labels.

Typed collection fields are tuples. Text is nonempty UTF-8-safe text; native content identities are `sha256:` plus 64 lowercase hexadecimal digits. `Scenario.digest` hashes the complete `Scenario.canonical()` mapping. Each record's `canonical()` is strict JSON data. Constructors reject invalid typed values with `DeclarationError`; booleans, floats, strings, and negative numbers are not durations/windows/targets. Optional metrics/targets use `None`, not an omitted field. Missing source evidence is represented by an empty reference tuple. Required outcome IDs are nonempty and unique; recorded IDs must be unique within the episode.

`scenario_from_data(mapping)` and `exercise_from_data(mapping)` parse exact JSON record shapes, including date conversion and typed outcome enums. They reject malformed records directly. The evaluator instead captures these row errors in a lossless intake transcript.

## Single evaluation core

```python
from iron_line import read_recovery, strict_loads, report_envelope
from pathlib import Path

declaration = strict_loads(Path('data/examples/recovery.json').read_text(encoding='utf-8'))
report = read_recovery(declaration, as_of='2026-10-20')
envelope = report_envelope(report, source_snapshot_refs=())
```

`read_recovery(declaration, *, as_of)` accepts a typed Declaration or strict JSON-compatible mapping and returns the complete native report as JSON primitives. The explicit date accepts `datetime.date` or exact `YYYY-MM-DD` text, not datetime or ambiguous ISO variants. No clock is consulted. The stages are supported-input validation, lossless row intake, identity/date applicability, separate metric/outcome comparisons, episode precedence, and nonaggregating scenario projection.

Applicable episode precedence is miss, missing material, aged, within declared targets. Identity mismatch/future dating preclude applicability. Other malformed exercise rows add missing material to otherwise matching episodes: a known miss remains a miss, while a favorable episode cannot conceal potentially contrary unknown data. Scenario summary states are unexercised, episodes-recorded, or unavailable, not success. The top-level `read_state` distinguishes no-scenarios, unavailable intake, and declaration-recorded.

## Serialization and custody

`strict_loads(text)` rejects duplicate fields, floats/nonfinite values, and invalid Unicode. `canonical_json(value)` returns sorted-key compact JSON with unchanged array order and no ASCII escaping. `content_digest(value)` is SHA-256 of its UTF-8 bytes. This is the declared native canonicalization, not an RFC 8785 claim and not a signature.

`archive_recovery(declaration, *, as_of)` produces a lossless supported-input archive. `load_archive(value)` validates the producing policy, shapes and content identities; it does not silently assert calculation correctness. `replay_archive(value)` explicitly recomputes and compares the entire archive/report/intake. `effective_policy()` exposes the exact evaluator/schema/registry/canonicalization policy.

`report_envelope(report, *, source_snapshot_refs=())` validates a complete native report by reconstructing its original input from intake and reproducing it, then binds the full report content identity and all scenario/episode/intake surfaces. Its common-envelope `registry_digest` and `report_ref` use bare 64-character lowercase hexadecimal SHA-256, without the native `sha256:` prefix. This transport projection does not change native scenario, report, or archive identities. It never accepts a caller-supplied instrument identity or a favorable projection. See [archive.md](archive.md).

`NONCLAIMS` travels in every report and envelope. `DeclarationError` separates rejected configuration/unsupported encoding from retained native unavailable row findings. No native function fetches a reference, grants permission, or authenticates a measurement.

Native figure export rejects XML 1.0-ineligible text with `ValueError` before writing SVGs or a successful registry. The native JSON/report domain remains unchanged; figure export does not silently rewrite declared identities.
