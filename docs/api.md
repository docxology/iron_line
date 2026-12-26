# Native API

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

Only failures of required outcomes create outcome misses. Additional recorded outcomes, including failed ones, remain visible but cannot satisfy a required outcome or change its comparison. The `IRON_OUTCOMES` registry rule describes this required-outcome policy; it does not broaden the evaluator to arbitrary additional checks.

## Serialization and custody

`strict_loads(text)` rejects duplicate fields, floats/nonfinite values, and invalid Unicode. `canonical_json(value)` returns sorted-key compact JSON with unchanged array order and no ASCII escaping. `content_digest(value)` is SHA-256 of its UTF-8 bytes. This is the declared native canonicalization, not an RFC 8785 claim and not a signature.
Integer tokens remain exact beyond the host interpreter's decimal-string digit
ceiling. Encoding, decoding, archive custody and displayed metrics use local
bounded-size decimal chunks; they do not change the process-wide security
setting, coerce integers to strings, or change existing supported canonical bytes.

`archive_recovery(declaration, *, as_of)` produces a lossless supported-input archive. `load_archive(value)` validates the producing policy, shapes and content identities; it does not silently assert calculation correctness. `replay_archive(value)` explicitly recomputes and compares the entire archive/report/intake. `effective_policy()` exposes the exact evaluator/schema/registry/canonicalization policy.

`report_envelope(report, *, source_snapshot_refs=())` validates a complete native report by reconstructing its original input from intake and reproducing it, then binds the full report content identity and all scenario/episode/intake surfaces. It projects that detached reproduced report: subsequent mutations of the caller's report cannot change the envelope, and envelope mutations cannot change the caller's report. The envelope remains ordinary mutable JSON data, not a tamper-proof container. Its common-envelope `registry_digest` and `report_ref` use bare 64-character lowercase hexadecimal SHA-256, without the native `sha256:` prefix. This transport projection does not change native scenario, report, or archive identities. It never accepts a caller-supplied instrument identity or a favorable projection. See [archive.md](archive.md).

`NONCLAIMS` travels in every report and envelope. `DeclarationError` separates rejected configuration/unsupported encoding from retained native unavailable row findings. No native function fetches a reference, grants permission, or authenticates a measurement.

Native figure export rejects raw displayed XML 1.0-ineligible text with `ValueError` before whitespace handling or writing SVGs or a successful registry. This includes vertical tab and form feed; these are not silently replaced or escaped into admissibility. The native JSON/report domain remains unchanged. Displayed scenario/exercise IDs are quoted JSON string representations with every whitespace scalar escaped (including space as `\u0020`) and literal backslashes escaped. Decoding these representations recovers the exact accepted IDs; visual line wrapping is presentational and uses conservative glyph-width and East Asian width estimates so text stays within its card, while registry alt text retains the unwrapped representations. Native values and digests do not change.

`iron_line.figures.build_all(output_dir, *, declaration, as_of)` accepts arbitrary supported caller declarations, not only the bundled synthetic example. Its captions make no synthetic/observed provenance assertion. A build replaces the owned SVG/report/registry set, removes builder-owned `.png` and `.provenance.json` files from earlier builds, and invalidates the registry and owned rasters if emission fails. `build_png(output_dir, figure_id)` and `build_cover_png(output_dir)` require the retained complete report, current native registry and full deterministic figure set to correspond before resolving or invoking a real renderer. Generated registries may contain SVG entries, raster entries, or both; raster output fields and the coherent cover binding remain checked. See [publication.md](publication.md). The distribution ships PEP 561 `py.typed` and types the public core, CLI and figure entry points.
