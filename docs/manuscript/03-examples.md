# Compare two records for one disruption

Start with `data/examples/recovery.json`. The disruption is loss of a selected artifact store. An acceptable restoration requires a matching manifest and a readable restored document. The scenario sets a restoration limit of 1,800 seconds, a recovery-point gap limit of 900 seconds and a 30-day review window. Procedure and environment digests are synthetic declarations. The native scenario digest binds the full scenario, including the limits and required outcomes.

Run `iron-line report data/examples/recovery.json --as-of 2026-10-20` from the checkout. Read `scenarios[0].episodes` in order. Both required outcomes are recorded as met in each row. The difference is measured seconds minus the limit in seconds.

| Recorded exercise | Restoration, measured / limit (s) | Recovery-point gap, measured / limit (s) | Primary finding |
| --- | ---: | ---: | --- |
| `episode-slow` | 2,400 / 1,800 (+600) | 600 / 900 (−300) | `IRON_TARGET_MISSED` |
| `episode-later-within` | 1,200 / 1,800 (−600) | 600 / 900 (−300) | `IRON_WITHIN_DECLARED_TARGETS` |

The earlier record preserves the restoration miss even though its gap meets the limit. The later record meets both declared limits. The scenario lists both episodes with `IRON_EPISODES_RECORDED`. The bundled example and installed-distribution check use the same fixture and review date. These values describe a synthetic declaration.

![Recorded restoration and recovery-point comparisons. The earlier episode exceeds the restoration limit by 600 seconds. Both gaps are 300 seconds below the limit, and the later episode meets both limits.](../../output/figures/iron-episode-comparisons.png){#fig:iron-episode-comparisons}

The figure builder reads the same evaluator output. Its registry binds the comparison plate and the cover pipeline to the complete native report. See the publication guide for raster reproduction.

## Decision boundaries

Hold the scenario and review date fixed. The native behavioral controls exercise these changes to the recorded episodes in `tests/test_recovery.py`.

| Variation | Primary finding | Reading |
| --- | --- | --- |
| Matching episode and both measurements equal the limits | `IRON_WITHIN_DECLARED_TARGETS` | A zero difference satisfies each limit when the required material is present. |
| Complete matching episode on September 20 | `IRON_WITHIN_DECLARED_TARGETS` | Age equals the 30-day window. |
| Complete matching episode on September 19 | `IRON_EXERCISE_AGED` | Age is 31 days and exceeds the window. |
| Future episode on October 21 or mismatched scenario, procedure or environment | `IRON_EXERCISE_NOT_APPLICABLE` | The record stays visible with the future or identity-mismatch flag. |
| Old episode with a recorded failed manifest and missing reference | `IRON_TARGET_MISSED` | The miss stays primary with the `aged` and `missing-material` flags. |

A null measurement or target leaves that comparison's difference null. A malformed or ambiguous exercise remains in the intake transcript and blocks favorable support. An empty exercise inventory leaves a valid scenario unexercised. An empty scenario inventory is explicitly no scenarios.

## Round-trip incomplete episodes

Start with the later record and make a duration-only copy with a null gap. Make a separate gap-only copy with a null duration and a distinct exercise ID. Retain the same scenario, procedure, environment, outcomes and review date. Archive the declaration, replay it, and export its `line.report-envelope/1.0` value. `test_incomplete_episodes_cannot_combine_into_success` checks the exact replay and the transported `report_ref`, episode IDs, metrics and `IRON_MATERIAL_MISSING` statuses. The complete transported vector shows where each measurement was recorded and where the corresponding field is absent. For canonical output and the reproducible CLI sequence, see the [standalone guide](../../STANDALONE.md).
