# The Iron Line

**0.2.0 · November 9, 2026 · private native instrument**

> What recovery is documented for this named disruption, and which declared targets are supported or missed by its recorded exercise?

Iron compares each recorded exercise with a bounded, content-identified scenario: subject, disruption, acceptable restored condition, procedure, environment, targets, required outcomes, and review window. Every episode stays separate. A later favorable run does not erase an earlier miss. There is no READY/RESILIENT aggregate, best-run selection, or cross-episode metric merging.

This standard-library package compares supplied records; it does not establish that an exercise occurred. Version 0.1.0 has a completed private [GitHub source release](https://github.com/docxology/iron_line/releases/tag/v0.1.0) and local qualification; its hosted native/figure jobs did not start because of the Actions budget. Current-version qualification and rendered artifacts are separate. No PyPI, DOI, or Zenodo publication is claimed or authorized here.

## Standalone use

Declared Python floor: 3.10; the CI matrix targets 3.10–3.15. No runtime dependencies or sibling imports.

```sh
python -m pip install .
iron-line report data/examples/recovery.json --as-of 2026-10-20
iron-line archive data/examples/recovery.json --as-of 2026-10-20 --output iron-archive.json
iron-line replay iron-archive.json
iron-line envelope data/examples/recovery.json --as-of 2026-10-20 --output iron-envelope.json
```

The same interface is available as `python -m iron_line`. Dates are mandatory, exact calendar dates; there is no implicit today. Exit 0 means a report was emitted, including negative/unavailable findings, not recovery success. Exit 2 means input/configuration/I/O rejection. See [standalone recipes](STANDALONE.md).

The synthetic teaching declaration has a slow episode (2400 seconds versus 1800) and a later episode (1200 versus 1800); each has a recorded 600-second recovery-point gap versus 900. Native CLI execution at the declared review date retains both statuses, respectively `IRON_TARGET_MISSED` and `IRON_WITHIN_DECLARED_TARGETS`; archive replay reproduces the complete report. These are computed synthetic examples, not observed drills. Procedure/environment hashes are explicitly caller-declared synthetic full SHA-256 identities; they do not authenticate a real runbook or environment. The scenario hash binds its complete canonical content.

## Semantics and boundaries

A matching episode with a failed required outcome or an over-limit measurement is target-missed, retaining simultaneous missing-material and aged flags. Otherwise missing material prevents a positive comparison; otherwise age strictly greater than the window is aged. Equality meets both time/target boundaries. Future/mismatched records cannot support the scenario. Missing targets, metrics, outcome evidence, and references are never zero or success. Malformed rows are retained unavailable; ambiguous exercise data prevents favorable support without erasing a recorded miss.

A scenario summary reports applicable episode identities or unexercised/unavailable state, never overall recovery success. Empty declarations explicitly say no scenarios. Strict JSON rejects duplicate keys, floats, nonfinite values, unsupported shapes, and unpaired surrogates; native row intake never silently drops a problematic exercise to improve a result.

Iron does **not** establish recovery, reliability, resilience, uptime, authenticity, actual custody, competence, compliance, consent, or permission. It neither fetches references nor authenticates observations. Red refusal and Violet boundaries remain uncompensated. [Full nonclaims](docs/nonclaims.md).

## Why a separate package?

A complete typed Silver recovery-rehearsal attachment or Blue verification attachment could preserve every proposed distinction. That is the strongest alternative, not a defeated design. The delegated architectural choice is to keep Silver's custody/rehearsal and Blue's ongoing-care projections and schemas focused while owning a narrow recorded numeric/outcome comparison here. Green remains learner practice. Independent empirical need, superiority over the typed extension, and passage of an earlier empirical admission protocol are **not established**. Synthetic cases distinguish this relation from current label coverage, not from the complete extension. [Dated choice](docs/design-decision.md).

## Source and publication

- [API](docs/api.md), [schemas and intake](docs/schema.md), [archive/envelope](docs/archive.md)
- [Documentation index](docs/README.md), [manuscript](docs/manuscript/README.md), [rendering and publication](docs/publication.md)
- [Changelog](CHANGELOG.md), [citation](CITATION.cff)

Native SVGs are deterministic projections of the complete report. PNGs use real librsvg rendering with source/output/renderer/environment provenance. Generated examples and plates are under `output/`; reproduce them using [native recipes](docs/publication.md). Local execution receipts remain private and separate from source and hosted CI. The repository is private; disclosure of source, reports, or references requires a separate review. Main/Witness may name the instrument without receiving private source provenance.

Daniel Ari Friedman · ORCID [0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096) · Active Inference Institute · daniel@activeinference.institute. Code Apache-2.0; prose CC-BY-4.0.
