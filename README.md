# The Iron Line

**Comparing recorded recovery exercises with declared targets**

Development version **2026.12.29** uses calendar versioning. Cite the exact commit when evaluating this candidate.

Iron gives a recovery reviewer a comparison for each recorded exercise. Supply a
bounded disruption, acceptable restored condition, procedure, environment,
targets, required outcomes, the episode records and a review date. The command
returns a JSON report of each episode's applicability, timing, recorded outcomes
and primary finding, retaining contrary and incomplete records. The archive and
replay preserve the complete comparison for later review.

## Clean-clone quickstart

Declared Python floor: 3.10; the CI matrix targets 3.10–3.15. No runtime dependencies or sibling imports.

```sh
git clone https://github.com/docxology/iron_line.git
cd iron_line
python -m venv .venv
. .venv/bin/activate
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

- [API](docs/api.md), [generated API index](docs/api/index.md), [schemas and intake](docs/schema.md), [archive/envelope](docs/archive.md)
- [Documentation index](docs/documentation-index.md), [verification](docs/verification.md), [repository standard](docs/repository-standard.md)
- [Manuscript](docs/manuscript/README.md), [rendering and publication](docs/publication.md)
- [Changelog](CHANGELOG.md), [citation](CITATION.cff)

Native SVGs are deterministic projections of the complete report. PNGs use real librsvg rendering with source/output/renderer/environment provenance. Generated examples and plates are under `output/`; clean-checkout manuscript SVGs are tracked under `docs/manuscript/figures/`. Reproduce them using the [native recipes](docs/publication.md). Software release **v0.2.2** is dated December 24, 2026 and has no assigned DOI. The December 10,
2026 working paper for software **0.2.1** has an
[edition DOI](https://doi.org/10.5281/zenodo.25069693) and a
[concept DOI](https://doi.org/10.5281/zenodo.25069692) for the publication series.
The [published software release uses tag v0.2.1](https://github.com/docxology/iron_line/releases/tag/v0.2.1);
the [corrective patch release uses tag v0.2.2](https://github.com/docxology/iron_line/releases/tag/v0.2.2).
See the [publication guide](docs/publication.md#source-and-release-history) for
the earlier GitHub releases, dates, and source revisions.

Daniel Ari Friedman · ORCID [0000-0001-6232-9096](https://orcid.org/0000-0001-6232-9096) · Active Inference Institute · daniel@activeinference.institute.

## Tests, license, and citation

- **Tests:** install the development extra (`uv sync --locked --extra dev`),
  then run the test suite with `uv run --no-sync python -m pytest -q` or
  `./run.sh test`. The full local check set—lint, typing, tests, version, API
  index, manuscript render/check, build reproducibility, and standard
  compliance—is recorded in [docs/verification.md](docs/verification.md).
- **License:** source code is Apache-2.0 ([LICENSE](LICENSE)); authored prose,
  manuscript, and figure artwork are CC BY 4.0
  ([LICENSE-CONTENT](LICENSE-CONTENT)); attribution is in [NOTICE](NOTICE).
- **Citation:** cite the software using [CITATION.cff](CITATION.cff) and see
  [the release guide](docs/guides/versioning-and-releases.md) for the v0.2.2
  software release and the v0.2.1 working-paper edition DOI.
- **Standard:** this repository follows the
  [docxology public-repository standard](docs/repository-standard.md).
