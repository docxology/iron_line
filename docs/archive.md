# Archive, replay, and common envelope

## Lossless supported-input archive · `iron.archive/1.0`

Exact keys: `schema_version`, `policy`, `declaration`, `review_date`, `declaration_digest`, `intake`, `report`, `report_digest`, `archive_digest`.

`declaration` preserves the complete supported JSON value, including malformed retained rows and their order. Supported input excludes duplicate-field JSON, floats/nonfinite numbers, and invalid Unicode because those are rejected before a declaration exists. Typed records project losslessly to their supported canonical representation; original whitespace, number spellings, or file bytes are not preserved. This is a supported-input archive, not forensic byte custody.

`policy` stores the exact native version, declaration/report schemas, evaluator identity, complete requirement registry snapshot/digest, canonicalization, invalid-row policy and precedence. Review date is explicit. SHA-256 identities bind declaration and complete report. `archive_digest` hashes the entire archive except itself. Canonicalization is UTF-8, sorted keys, compact separators, unchanged array order, no float/ASCII coercion. Caller-declared full procedure/environment digests are accepted as declared identities, not verified source content.

`load_archive` rejects incompatible producing contracts, unsupported shapes, broken content identities, contradictory metadata correspondence and declaration scenario/exercise rows that do not match retained intake raw rows. A content-valid container is not proof of a correct calculation. `replay_archive` separately recomputes the complete report/intake/archive under the exact effective contract and requires full canonical correspondence. Altering an unfavorable status and recomputing outer hashes does not pass replay. Future native contracts must explicitly support old producing contracts or reject them; this implementation supports only its exact policy. There is no implicit migration to today's evaluator.

The requirement registry digest includes rule text, not just requirement IDs. Clarifying `IRON_OUTCOMES` to explicitly scope failures to required outcomes changes the producing registry/policy and therefore new report/envelope/archive identities, without changing evaluator semantics or schema shapes. Archives issued under the former exact producing contract remain historical artifacts for their original producer; they are not silently upgraded or accepted under relabeled current metadata.

Neither operation fetches sources, verifies an exercise happened, validates a clock, authenticates an author, or establishes that all relevant episodes were submitted. Hashes provide content correspondence, not provenance authentication or completeness across authored revisions.

## Envelope · `line.report-envelope/1.0`

The local literal has exactly the established ten fields:

1. `schema_version`: `line.report-envelope/1.0`
2. `line_id`: `iron_line`
3. `subject_id`: native subject
4. `review_date`: explicit native review date
5. `registry_version`: producing native package version, retained with the report
6. `registry_digest`: native requirement registry SHA-256 as bare 64-character lowercase hexadecimal
7. `native_status`: `read_state`, full `scenarios` vector, `unassigned_exercises`, and complete `intake`
8. `report_ref`: SHA-256 of the **complete** canonical report as bare 64-character lowercase hexadecimal
9. `source_snapshot_refs`: caller-declared unique text references; empty is allowed
10. `scope_and_nonclaims`: intact native limitations

These two common-envelope digests omit the native `sha256:` prefix. Native scenario, report, and archive identities retain their tagged form.

Export replays the report's retained raw input and rejects incomplete, altered, or cross-instrument reports. It projects the already reproduced detached report, including nested outcomes, comparisons, raw intake, unassigned exercises, and nonclaims; no mutable report branch is shared with the caller. Later caller edits do not change the exported content or its reference, and envelope edits do not change the original report. The returned envelope is still mutable JSON: callers must preserve its correspondence after export. It does not accept an identity override. All episodes and their negative findings travel, not a scalar success score. Source refs imply no authenticity. Empty refs allow a separately disclosure-reviewed synthetic export, not unreviewed publication of private data.

Main reads the native declaration/binding vocabulary, not recovery outcomes.
Witness can store envelopes within its independently declared bounded JSON
domain; its integer-size budget may refuse a native-valid large metric.
Neither subsystem turns this reading into permission or offsets Red/Violet
restrictions. Private repository/source/receipt provenance must remain private;
only explicitly reviewed synthetic exports may leave this boundary.
