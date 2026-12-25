# Compare two records for one disruption

Start with `data/examples/recovery.json`. The disruption is loss of a selected artifact store. An acceptable restoration requires a matching manifest and a readable restored document. The scenario sets a restoration limit of 1,800 seconds, a recovery-point gap limit of 900 seconds and a 30-day review window. Procedure and environment digests are synthetic declarations. The native scenario digest binds the full scenario, including the limits and required outcomes.

Run `iron-line report data/examples/recovery.json --as-of 2026-10-20` from the checkout. Read `scenarios[0].episodes` in order. Both required outcomes are recorded as met in each row. The difference is measured seconds minus the limit in seconds.

| Recorded exercise | Restoration, measured / limit (s) | Recovery-point gap, measured / limit (s) | Primary finding |
| --- | ---: | ---: | --- |
| Earlier episode | 2,400 / 1,800 (+600) | 600 / 900 (−300) | Target missed |
| Later episode | 1,200 / 1,800 (−600) | 600 / 900 (−300) | Within declared targets |

The earlier record, `episode-slow`, retains `IRON_TARGET_MISSED` because of the restoration time. Its gap meets the limit. The later record, `episode-later-within`, has `IRON_WITHIN_DECLARED_TARGETS` because both measurements meet their declared limits and the required outcomes are recorded met. The scenario lists both episodes with `IRON_EPISODES_RECORDED`. The bundled example and installed-distribution check use the same fixture and review date. These values describe a synthetic declaration.

![Recorded restoration and recovery-point comparisons. The earlier episode exceeds the restoration limit by 600 seconds. Both gaps are 300 seconds below the limit, and the later episode meets both limits.](figures/iron-episode-comparisons.svg){#fig:iron-episode-comparisons}

The figure builder reads the same evaluator output. Its registry binds the comparison plate and the cover pipeline to the complete native report. The disclosure-reviewed SVG plate is tracked under `docs/manuscript/figures` so a clean checkout resolves the figure without running the builder. See the publication guide for raster reproduction.

## Decision boundaries

Hold the scenario and review date fixed. The native behavioral controls exercise these changes to the recorded episodes in `tests/test_recovery.py`.

| Variation | Primary finding | Reading |
| --- | --- | --- |
| Matching episode and both measurements equal the limits | Within declared targets | A zero difference satisfies each limit when the required material is present. |
| Complete matching episode on September 20 | Within declared targets | Age equals the 30-day window. |
| Complete matching episode on September 19 | Aged | Age is 31 days and exceeds the window. |
| Future episode on October 21 or mismatched scenario, procedure or environment | Inapplicable | The record stays visible with the future or identity-mismatch flag. |
| Old episode with a recorded failed manifest and missing reference | Target missed | The miss stays primary with the `aged` and `missing-material` flags. |

A null measurement or target leaves that comparison's difference null. A malformed or ambiguous exercise remains in the intake transcript and blocks favorable support. An empty exercise inventory leaves a valid scenario unexercised. An empty scenario inventory is explicitly no scenarios.

## Round-trip incomplete episodes

Start with the later record and make a duration-only copy with a null gap. Make a separate gap-only copy with a null duration and a distinct exercise ID. Retain the same scenario, procedure, environment, outcomes and review date. Archive the declaration, replay it, and export its `line.report-envelope/1.0` value. `test_incomplete_episodes_cannot_combine_into_success` checks the exact replay and the transported `report_ref`, episode IDs, metrics and `IRON_MATERIAL_MISSING` statuses. The complete transported vector shows where each measurement was recorded and where the corresponding field is absent.

Save that edited declaration as `incomplete.json`, then run the following commands from a directory where you have the installed `iron-line` entry point.

```sh
iron-line archive incomplete.json --as-of 2026-10-20 --output archive.json
iron-line replay archive.json --output replayed-report.json
iron-line envelope incomplete.json --as-of 2026-10-20 --output envelope.json
```

The envelope's `native_status.scenarios` carries the same episode array as the replayed report. `report_ref` is the SHA-256 of canonical report JSON without its final transport newline.
