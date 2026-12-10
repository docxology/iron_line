# Content custody and limitations

## Report, archive, replay and envelope

The complete native report retains the original supported row values in an indexed intake transcript, the explicit review date and declaration identity, native/schema/evaluator/registry identities, all scenario and episode surfaces, unassigned exercises and nonclaims. Native output is strict JSON primitives. A compact scalar success projection would omit material needed to read contrary or unavailable records and is deliberately absent.

The archive stores that complete declaration, intake and report alongside the exact effective producing policy: native version, schema identities, evaluator identity, requirement registry snapshot/digest, canonicalization and precedence. Separate content identities bind the declaration, report and entire archive body. It is lossless for supported input values, not original file whitespace or duplicate-field bytes that strict intake rejects.

Loading checks supported contract, shapes and content identities. Explicit replay recomputes the entire archive and requires canonical correspondence, including the original declaration, review date, intake and report. Re-signing outer hashes after changing a target-missed status to a favorable status does not establish replay correspondence. Incompatible producing contracts fail explicitly rather than silently using today's semantics.

The common envelope uses the established local `line.report-envelope/1.0` literal and exactly ten fields: schema version, line ID, subject ID, review date, registry version/digest, native status, report reference, source snapshot references, and scope/nonclaims. Native status retains the read state, complete scenario/episode vector, unassigned exercises and intake. The report reference binds the complete report, not a favorable projection. Export validates the native report's full correspondence and coherent instrument identity. Empty source snapshot references are allowed for separately disclosure-reviewed synthetic exports; references otherwise remain caller declarations rather than authentication.

## Epistemic and temporal limits

The input inventory is authored. Neither replay nor a content hash proves the submitter included every contrary episode, retained records across earlier declarations, controlled an actual environment, measured a duration correctly, or performed a drill. The archive cannot verify completeness across caller-authored revisions. A reviewer may use Witness to record relations and returns, but Iron neither performs that governance nor turns recorded relations into measurement truth.

Scenario scope also limits interpretation. Restoring a selected readable document does not establish full service restoration, consistency of all records, successful failback, or recovery from an unmodeled disruption. Calendar aging follows the declared review window; it is not a derived estimate of reliability decay. Integer seconds are explicit measurement resolution, not a model of uncertainty. No inferred precision, probability of future success or availability estimate is supplied.

There is no claim of actual custody, competence, legal compliance, consent, ownership or permission. A favorable result does not override Red refusal or Violet restrictions. The instrument does not fetch references, contact services, change a system, restore a backup or disclose material on an author's behalf. Private reports may contain sensitive raw malformed data and source identities; publication requires separate disclosure review.

## Reproduction and publication limits

Deterministic SVG source is distinct from portable raster byte identity. Real PNG construction records librsvg executable/version/hash, environment and platform, available font inventory identity, native builder/core source hashes, report/registry identities and SVG/PNG hashes. These records describe an actual build when performed; they do not bundle all fonts, dynamic libraries or portable rendering dependencies. The cover shows the review pipeline and counts the recorded primary episode findings in the evaluated declaration.

The source includes behavior tests and CI definitions covering Python 3.10–3.15. Private source-bound local qualification receipts, generated synthetic reports and real raster provenance are separate from hosted CI, manuscript rendering and release publication. This manuscript does not certify those external publication steps. The separate architectural choice remains open to future evidence: a complete typed Silver/Blue extension could preserve this entire comparison relation.
