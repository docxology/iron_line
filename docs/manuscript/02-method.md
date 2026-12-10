# How Iron evaluates an episode

## Scenario and exercise records

A frozen scenario records a subject and scenario ID, bounded disruption, acceptable restored condition, procedure reference and full SHA-256 digest, environment reference and full digest, optional restoration and recovery-point targets in integer seconds, nonempty unique required outcome IDs, an explicit nonnegative integer review window in calendar days, and source references. Null targets mean explicitly unrecorded targets. They are not zero or optional evidence for success.

A frozen exercise records its own ID, scenario ID and digest, procedure digest, environment reference/digest, date, nullable measured restoration duration and recovery-point gap, typed outcome results, and source references. An outcome is recorded met, failed or unrecorded and has its own reference inventory. Typed constructors reject booleans, floats, strings and negative numbers as seconds/windows. Required outcome results cannot be duplicated within a parsed exercise.

JSON decoding first rejects duplicate object fields, nonfinite values, floats, unsupported value types and unpaired Unicode surrogates. Exact top-level keys and array shapes are configuration requirements. The staged evaluator then retains every supported raw row. A malformed scenario/exercise is unavailable with its index, raw input and errors; it is not silently removed. Duplicate identities remain visible. Unparseable or duplicate exercises may conceal contrary evidence, so otherwise favorable episodes receive missing-material findings. A recorded applicable miss is not suppressed by this uncertainty.

## Match the scenario identity

Let $C(x)$ be compact sorted-key JSON, with unchanged array order, non-ASCII text retained, integer-only numbers and valid UTF-8. Define

$$H(x)=\operatorname{SHA256}(\operatorname{UTF8}(C(x))).$$

The implementation spells its content IDs `sha256:` followed by 64 lowercase hexadecimal digits. The scenario identity $H(S)$ includes all scenario fields, not merely an ID or procedure name: targets, subject, restored condition, required outcomes, review window and source inventory are bound. Editing a target therefore does not inherit a previously favorable exercise bound to the old scenario.

For an exercise associated with the same scenario ID, identity applicability requires

$$I(e,S)=[e.s=H(S)]\land[e.p=S.p]\land[e.envref=S.envref]\land[e.envdigest=S.envdigest].$$

Procedure/environment digests may be explicitly caller-declared full identities. Iron compares their spelling but never fetches their content or authenticates the source. A canonical scenario digest is a computed content identity; the two uses of digest must not be confused.

## Apply the review date and targets

At explicit review date $d$, age is $a(e,d)=d-e.date$ in calendar days. Applicability requires $I(e,S)$ and $a\geq0$. Future or mismatched episodes remain visible but cannot support the current scenario. Aging is $a>w$, where $w$ is the scenario review window; equality stays inside.

For measured duration $m$ and supplied target $t$, the signed comparison is

$$\Delta=m-t.$$

A positive delta is over target, zero meets equality, and a negative delta is a margin. If either value is null, no delta is manufactured. Restoration duration and recovery-point gap are evaluated independently in each episode. Any required recorded failed outcome or positive delta is a miss. Missing targets, measurements, required outcomes, scenario/exercise references or required-outcome references are missing material. An unrecorded required outcome is missing, not met. A failed required outcome remains contrary evidence even when its reference is missing.

## Assign the primary finding and retain the flags

The single evaluator applies the following episode precedence: identity mismatch/future date gives not-applicable; otherwise a recorded miss gives target-missed; otherwise missing material gives material-missing; otherwise age strictly beyond the window gives aged; otherwise the episode is within declared targets. Flags retain all simultaneous missing, aged and missed surfaces even when the primary status is a miss.

No scenario success aggregate is calculated. A scenario summary records applicable episode identities, unexercised state when none apply, or unavailable state for blocking intake. Every episode remains separate in input order. The top-level read state distinguishes no-scenarios, unavailable intake and declaration-recorded. Reports, CLI output, archive/replay, figures and envelope projection all consume this evaluator; none implements a second target calculation.
