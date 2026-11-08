# Worked examples

The strict JSON declaration in `data/examples/recovery.json` describes synthetic loss of a selected artifact store. Its acceptable restored condition requires both a matching manifest and a readable restored document. Declared limits are 1800 restoration seconds and a 900-second recovery-point gap. The review window is 30 calendar days. Procedure and environment identities are explicitly caller-declared synthetic full digests; they are not fetched or authenticated. The canonical scenario identity binds all scenario content. These are specification examples, not observed drills or executed results.

At review date October 20, 2026, `episode-slow` is dated October 19 and records 2400 restoration seconds and a 600-second recovery-point gap. Both required outcomes are recorded met with synthetic references. Its restoration delta is $2400-1800=600$ seconds; its gap delta is $600-900=-300$ seconds. The expected episode result is target-missed. A good gap does not compensate for the restoration miss.

The later episode on October 20 records 1200 restoration seconds and the same 600-second gap, again with both required outcomes recorded met. Its expected result is within declared targets, with a 600-second restoration margin and a 300-second gap margin. The slow episode remains target-missed. The scenario summary says episodes-recorded with both identities; it never says ready or resilient.

![All recorded synthetic recovery episodes, including the 600-second restoration miss and the later within-target episode. Each episode retains its own metric comparisons; there is no overall recovery score.](../../output/figures/iron-episode-comparisons.png){#fig:iron-episode-comparisons}

The figure builder obtains these displayed values from the native report and records that complete report's content identity. The figure is not a separate calculator. Its raster output requires real librsvg execution with recorded renderer/source/output provenance; no raster output or execution receipt is claimed in this authored manuscript.

## Boundary variations

A matching complete episode dated September 20 at the October 20 review has age 30 and remains inside the window. September 19 gives age 31 and is aged. October 21 is future, cannot support the current reading, and remains visible as not applicable. Changing a current target, required outcome, procedure identity or environment without rebinding the exercise prevents inherited support.

Removing a restoration metric makes it missing material, not an instantaneous restoration. An unrecorded target also prevents within-targets. Recording a failed required manifest outcome yields target-missed even if restoration is fast. If the record is simultaneously old and lacks outcome references, the miss remains primary while aged and missing flags survive.

A fast duration-only episode and a separate gap-only episode are both incomplete. Their measurements do not combine. Likewise, missing outcome IDs cannot be filled by unrelated extra outcome IDs or by another episode. A malformed exercise remains in the intake transcript and prevents a superficially favorable surviving row from concealing possible contrary material. Duplicate IDs do not authorize choosing the better duplicate.

An empty exercise inventory leaves a valid scenario unexercised. An empty scenario inventory is explicitly no-scenarios. All-invalid rows are unavailable rather than empty success. A complete custody/rehearsal declaration in Silver or a complete care declaration in Blue does not manufacture Iron observations. Conversely, a within-target Iron episode cannot repair a refusal, create consent or authorize release of private data.
