"""Scenario-bound recorded comparisons. No network, clock, or sibling evaluators."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date
from enum import Enum
import hashlib
import json
import re
from typing import Any

from . import __version__

SCHEMA = "iron.declaration/1.0"
REPORT_SCHEMA = "iron.report/1.0"
EVALUATOR = "iron.recorded-target-comparison/1.0"


class DeclarationError(ValueError):
    """Unsupported configuration or malformed strict JSON."""


class Outcome(str, Enum):
    IRON_MET = "IRON_MET"
    IRON_FAILED = "IRON_FAILED"
    IRON_UNRECORDED = "IRON_UNRECORDED"


class Status(str, Enum):
    IRON_WITHIN_DECLARED_TARGETS = "IRON_WITHIN_DECLARED_TARGETS"
    IRON_TARGET_MISSED = "IRON_TARGET_MISSED"
    IRON_MATERIAL_MISSING = "IRON_MATERIAL_MISSING"
    IRON_EXERCISE_AGED = "IRON_EXERCISE_AGED"
    IRON_EXERCISE_NOT_APPLICABLE = "IRON_EXERCISE_NOT_APPLICABLE"
    IRON_UNEXERCISED = "IRON_UNEXERCISED"
    IRON_EPISODES_RECORDED = "IRON_EPISODES_RECORDED"
    IRON_UNAVAILABLE = "IRON_UNAVAILABLE"
    IRON_NO_SCENARIOS = "IRON_NO_SCENARIOS"
    IRON_DECLARATION_RECORDED = "IRON_DECLARATION_RECORDED"


class IntakeStatus(str, Enum):
    IRON_ACCEPTED = "IRON_ACCEPTED"
    IRON_RETAINED_UNAVAILABLE = "IRON_RETAINED_UNAVAILABLE"


@dataclass(frozen=True)
class Requirement:
    requirement_id: str
    rule: str


IRON_REQUIREMENTS = (
    Requirement(
        "IRON_IDENTITY",
        "Compare only exact scenario content, procedure digest and environment identity; retain other episodes.",
    ),
    Requirement(
        "IRON_TIME",
        "Future episodes cannot support a reading; age greater than the declared integer day window is aged; equality is inside.",
    ),
    Requirement(
        "IRON_RESTORE",
        "Compare a recorded integer restore duration to its scenario target; equality meets the limit; null is not zero.",
    ),
    Requirement(
        "IRON_RECOVERY_POINT",
        "Compare the recorded integer recovery-point gap independently to its scenario target; no cross-episode merging.",
    ),
    Requirement(
        "IRON_OUTCOMES",
        "Every required outcome must be recorded met with a source reference; a recorded required failure is a miss; additional outcomes remain visible.",
    ),
    Requirement(
        "IRON_PRECEDENCE",
        "Applicable miss precedes missing material, then aged, then within targets; all simultaneous flags survive.",
    ),
    Requirement(
        "IRON_RETENTION",
        "Keep every input row and episode, including malformed, duplicate, failed and nonmatching episodes; no aggregate success.",
    ),
)

NONCLAIMS = (
    "Recorded declarations and comparisons only; no claim that an exercise happened, references were fetched, or observations are truthful.",
    "No future recovery, reliability, resilience, uptime, custody, competence, consent, legal compliance, or permission conclusion.",
    "No best-run selection, episode metric merging, aggregate READY/RESILIENT, or compensation for Red refusal or Violet boundaries.",
    "Caller-declared references and content digests do not authenticate their sources.",
)


def _text(value, label):
    if type(value) is not str or not value.strip():
        raise DeclarationError(f"{label}: nonempty text required")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise DeclarationError(f"{label}: unpaired Unicode surrogate") from exc
    return value


def _integer(value, label, *, optional=False):
    if optional and value is None:
        return None
    if type(value) is not int or value < 0:
        raise DeclarationError(f"{label}: nonnegative integer required (not boolean/float)")
    return value


def _digest(value, label):
    if type(value) is not str or re.fullmatch(r"sha256:[0-9a-f]{64}", value) is None:
        raise DeclarationError(f"{label}: sha256: plus 64 lowercase hexadecimal digits required")
    return value


def _date(value, label):
    if type(value) is date:
        return value
    if type(value) is not str or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value) is None:
        raise DeclarationError(f"{label}: exact YYYY-MM-DD required")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise DeclarationError(f"{label}: invalid calendar date") from exc


def _strings(value, label, *, nonempty=False):
    if type(value) not in (list, tuple):
        raise DeclarationError(f"{label}: array required")
    result = tuple(_text(item, label) for item in value)
    if nonempty and not result:
        raise DeclarationError(f"{label}: at least one item required")
    if len(set(result)) != len(result):
        raise DeclarationError(f"{label}: duplicate values")
    return result


def _shape(value, fields, label):
    if type(value) is not dict or set(value) != set(fields):
        raise DeclarationError(f"{label}: exact fields required: {', '.join(fields)}")


def _json_value(value):
    if value is None or type(value) in (bool, int):
        return
    if type(value) is str:
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise DeclarationError("unpaired Unicode surrogate") from exc
        return
    if type(value) is list:
        for item in value:
            _json_value(item)
        return
    if type(value) is dict and all(type(key) is str for key in value):
        for key, item in value.items():
            _json_value(key)
            _json_value(item)
        return
    raise DeclarationError("unsupported JSON value (floats are not supported)")


def _integer_text(value):
    """Exact local decimal formatting, independent of the host digit ceiling."""
    negative = value < 0
    magnitude = -value if negative else value
    if magnitude < 1_000_000_000:
        return str(value)
    chunks = []
    while magnitude:
        magnitude, chunk = divmod(magnitude, 1_000_000_000)
        chunks.append(chunk)
    leading = str(chunks.pop())
    return (
        ("-" if negative else "") + leading + "".join(f"{chunk:09d}" for chunk in reversed(chunks))
    )


def _parse_integer(token):
    """Decode JSON integer tokens through bounded-size decimal chunks."""
    negative = token.startswith("-")
    start = 1 if negative else 0
    value = 0
    for offset in range(start, len(token), 9):
        chunk = token[offset : offset + 9]
        value = value * 10 ** len(chunk) + int(chunk)
    return -value if negative else value


def _json_text(value):
    if type(value) is int:
        return _integer_text(value)
    if type(value) is list:
        return "[" + ",".join(_json_text(item) for item in value) + "]"
    if type(value) is dict:
        return (
            "{"
            + ",".join(
                json.dumps(key, ensure_ascii=False) + ":" + _json_text(value[key])
                for key in sorted(value)
            )
            + "}"
        )
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def canonical_json(value: object) -> str:
    """Canonical UTF-8-safe JSON: sorted keys, no whitespace or float coercion."""
    try:
        _json_value(value)
        return _json_text(value)
    except (ValueError, RecursionError) as exc:
        raise DeclarationError(str(exc)) from exc


def content_digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def strict_loads(text: str) -> Any:
    if type(text) is not str:
        raise DeclarationError("strict_loads requires JSON text")

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise DeclarationError(f"duplicate JSON field: {key}")
            result[key] = value
        return result

    def constant(value):
        raise DeclarationError(f"nonfinite JSON number: {value}")

    try:
        result = json.loads(
            text, object_pairs_hook=pairs, parse_constant=constant, parse_int=_parse_integer
        )
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise DeclarationError(str(exc)) from exc
    try:
        _json_value(result)
    except RecursionError as exc:
        raise DeclarationError("JSON nesting exceeds the supported interpreter depth") from exc
    return result


def registry_data(registry: tuple[Requirement, ...] = IRON_REQUIREMENTS) -> list[dict[str, Any]]:
    if (
        type(registry) is not tuple
        or not registry
        or any(type(r) is not Requirement for r in registry)
    ):
        raise DeclarationError("registry must be a nonempty tuple of Requirement")
    return [
        {"requirement_id": _text(r.requirement_id, "requirement_id"), "rule": _text(r.rule, "rule")}
        for r in registry
    ]


def registry_digest(registry: tuple[Requirement, ...] = IRON_REQUIREMENTS) -> str:
    return content_digest(registry_data(registry))


@dataclass(frozen=True)
class Scenario:
    subject_id: str
    scenario_id: str
    disruption: str
    restored_condition: str
    procedure_ref: str
    procedure_digest: str
    environment_ref: str
    environment_digest: str
    max_restore_seconds: int | None
    max_recovery_point_gap_seconds: int | None
    required_outcomes: tuple[str, ...]
    review_window_days: int
    source_refs: tuple[str, ...]

    def __post_init__(self):
        for field in (
            "subject_id",
            "scenario_id",
            "disruption",
            "restored_condition",
            "procedure_ref",
            "environment_ref",
        ):
            _text(getattr(self, field), field)
        for field in ("procedure_digest", "environment_digest"):
            _digest(getattr(self, field), field)
        for field in ("max_restore_seconds", "max_recovery_point_gap_seconds"):
            _integer(getattr(self, field), field, optional=True)
        _integer(self.review_window_days, "review_window_days")
        if type(self.required_outcomes) is not tuple or type(self.source_refs) is not tuple:
            raise DeclarationError("typed record arrays must be tuples")
        _strings(self.required_outcomes, "required_outcomes", nonempty=True)
        _strings(self.source_refs, "source_refs")

    def canonical(self) -> dict[str, Any]:
        return {
            "subject_id": self.subject_id,
            "scenario_id": self.scenario_id,
            "disruption": self.disruption,
            "restored_condition": self.restored_condition,
            "procedure_ref": self.procedure_ref,
            "procedure_digest": self.procedure_digest,
            "environment_ref": self.environment_ref,
            "environment_digest": self.environment_digest,
            "max_restore_seconds": self.max_restore_seconds,
            "max_recovery_point_gap_seconds": self.max_recovery_point_gap_seconds,
            "required_outcomes": list(self.required_outcomes),
            "review_window_days": self.review_window_days,
            "source_refs": list(self.source_refs),
        }

    @property
    def digest(self) -> str:
        return content_digest(self.canonical())


@dataclass(frozen=True)
class OutcomeResult:
    outcome_id: str
    result: Outcome
    source_refs: tuple[str, ...]

    def __post_init__(self):
        _text(self.outcome_id, "outcome_id")
        if type(self.result) is not Outcome or type(self.source_refs) is not tuple:
            raise DeclarationError("typed outcome enum and reference tuple required")
        _strings(self.source_refs, "source_refs")

    def canonical(self) -> dict[str, Any]:
        return {
            "outcome_id": self.outcome_id,
            "result": self.result.value,
            "source_refs": list(self.source_refs),
        }


@dataclass(frozen=True)
class Exercise:
    exercise_id: str
    scenario_id: str
    scenario_digest: str
    procedure_digest: str
    environment_ref: str
    environment_digest: str
    performed_on: date
    restore_seconds: int | None
    recovery_point_gap_seconds: int | None
    outcomes: tuple[OutcomeResult, ...]
    source_refs: tuple[str, ...]

    def __post_init__(self):
        for field in ("exercise_id", "scenario_id", "environment_ref"):
            _text(getattr(self, field), field)
        for field in ("scenario_digest", "procedure_digest", "environment_digest"):
            _digest(getattr(self, field), field)
        if type(self.performed_on) is not date:
            raise DeclarationError("typed performed_on must be datetime.date")
        for field in ("restore_seconds", "recovery_point_gap_seconds"):
            _integer(getattr(self, field), field, optional=True)
        if type(self.outcomes) is not tuple or any(
            type(o) is not OutcomeResult for o in self.outcomes
        ):
            raise DeclarationError("typed outcomes must be a tuple of OutcomeResult")
        ids = [o.outcome_id for o in self.outcomes]
        if len(set(ids)) != len(ids):
            raise DeclarationError("duplicate outcome_id")
        if type(self.source_refs) is not tuple:
            raise DeclarationError("typed source_refs must be a tuple")
        _strings(self.source_refs, "source_refs")

    def canonical(self) -> dict[str, Any]:
        return {
            "exercise_id": self.exercise_id,
            "scenario_id": self.scenario_id,
            "scenario_digest": self.scenario_digest,
            "procedure_digest": self.procedure_digest,
            "environment_ref": self.environment_ref,
            "environment_digest": self.environment_digest,
            "performed_on": self.performed_on.isoformat(),
            "restore_seconds": self.restore_seconds,
            "recovery_point_gap_seconds": self.recovery_point_gap_seconds,
            "outcomes": [o.canonical() for o in self.outcomes],
            "source_refs": list(self.source_refs),
        }


@dataclass(frozen=True)
class Declaration:
    subject_id: str
    scenarios: tuple[Scenario, ...]
    exercises: tuple[Exercise, ...]

    def __post_init__(self):
        _text(self.subject_id, "subject_id")
        if type(self.scenarios) is not tuple or any(
            type(s) is not Scenario for s in self.scenarios
        ):
            raise DeclarationError("scenarios must be a tuple of Scenario")
        if type(self.exercises) is not tuple or any(
            type(e) is not Exercise for e in self.exercises
        ):
            raise DeclarationError("exercises must be a tuple of Exercise")

    def canonical(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA,
            "subject_id": self.subject_id,
            "scenarios": [s.canonical() for s in self.scenarios],
            "exercises": [e.canonical() for e in self.exercises],
        }


SCENARIO_FIELDS = (
    "subject_id",
    "scenario_id",
    "disruption",
    "restored_condition",
    "procedure_ref",
    "procedure_digest",
    "environment_ref",
    "environment_digest",
    "max_restore_seconds",
    "max_recovery_point_gap_seconds",
    "required_outcomes",
    "review_window_days",
    "source_refs",
)
EXERCISE_FIELDS = (
    "exercise_id",
    "scenario_id",
    "scenario_digest",
    "procedure_digest",
    "environment_ref",
    "environment_digest",
    "performed_on",
    "restore_seconds",
    "recovery_point_gap_seconds",
    "outcomes",
    "source_refs",
)


def scenario_from_data(row: Any) -> Scenario:
    _shape(row, SCENARIO_FIELDS, "scenario")
    return Scenario(
        **{
            **row,
            "required_outcomes": _strings(
                row["required_outcomes"], "required_outcomes", nonempty=True
            ),
            "source_refs": _strings(row["source_refs"], "source_refs"),
        }
    )


def exercise_from_data(row: Any) -> Exercise:
    _shape(row, EXERCISE_FIELDS, "exercise")
    if type(row["outcomes"]) is not list:
        raise DeclarationError("outcomes: array required")
    outcomes = []
    for item in row["outcomes"]:
        _shape(item, ("outcome_id", "result", "source_refs"), "outcome")
        try:
            result = Outcome(item["result"])
        except (ValueError, TypeError) as exc:
            raise DeclarationError("unsupported outcome result") from exc
        outcomes.append(
            OutcomeResult(item["outcome_id"], result, _strings(item["source_refs"], "source_refs"))
        )
    return Exercise(
        **{
            **row,
            "performed_on": _date(row["performed_on"], "performed_on"),
            "outcomes": tuple(outcomes),
            "source_refs": _strings(row["source_refs"], "source_refs"),
        }
    )


def _declaration_data(declaration):
    if type(declaration) is Declaration:
        declaration = declaration.canonical()
    # Detached, lossless supported input; no mutation of caller-owned data.
    declaration = strict_loads(canonical_json(declaration))
    _shape(declaration, ("schema_version", "subject_id", "scenarios", "exercises"), "declaration")
    if declaration["schema_version"] != SCHEMA:
        raise DeclarationError("unsupported declaration schema")
    _text(declaration["subject_id"], "subject_id")
    if type(declaration["scenarios"]) is not list or type(declaration["exercises"]) is not list:
        raise DeclarationError("scenarios and exercises must be arrays")
    return declaration


def _intake(rows, parser, kind):
    parsed, transcript = [], []
    id_field = "scenario_id" if kind == "scenario" else "exercise_id"
    counts = Counter(
        row.get(id_field) for row in rows if type(row) is dict and type(row.get(id_field)) is str
    )
    for index, row in enumerate(rows):
        errors = []
        try:
            record = parser(row)
        except DeclarationError as exc:
            record = None
            errors.append(str(exc))
        if type(row) is dict and type(row.get(id_field)) is str and counts[row[id_field]] > 1:
            errors.append(f"duplicate {id_field}")
        parsed.append(record)
        transcript.append(
            {
                "kind": kind,
                "index": index,
                "status": (
                    IntakeStatus.IRON_RETAINED_UNAVAILABLE if errors else IntakeStatus.IRON_ACCEPTED
                ).value,
                "errors": errors,
                "raw": row,
            }
        )
    return parsed, transcript


def _episode(scenario, exercise, as_of, blocking):
    flags, missing, misses = [], [], []
    identity = {
        "scenario": exercise.scenario_digest == scenario.digest,
        "procedure": exercise.procedure_digest == scenario.procedure_digest,
        "environment": exercise.environment_ref == scenario.environment_ref
        and exercise.environment_digest == scenario.environment_digest,
    }
    age = (as_of - exercise.performed_on).days
    if not all(identity.values()):
        flags.append("identity-mismatch")
    if age < 0:
        flags.append("future-exercise")
    applicable = all(identity.values()) and age >= 0
    if blocking:
        flags.append("intake-blocked")
        missing.append("intake:unavailable-data")
    aged = age > scenario.review_window_days
    if aged:
        flags.append("aged")
    comparisons = {}
    for name, measured, target in (
        ("restore", exercise.restore_seconds, scenario.max_restore_seconds),
        (
            "recovery_point_gap",
            exercise.recovery_point_gap_seconds,
            scenario.max_recovery_point_gap_seconds,
        ),
    ):
        if target is None:
            missing.append(name + ":target-unrecorded")
        if measured is None:
            missing.append(name + ":measurement-unrecorded")
        delta = None if measured is None or target is None else measured - target
        if delta is not None and delta > 0:
            misses.append(name)
        comparisons[name] = {
            "measured_seconds": measured,
            "limit_seconds": target,
            "over_limit_seconds": delta,
        }
    if not scenario.source_refs:
        missing.append("scenario:source-refs")
    if not exercise.source_refs:
        missing.append("exercise:source-refs")
    outcomes = {o.outcome_id: o for o in exercise.outcomes}
    for required in scenario.required_outcomes:
        outcome = outcomes.get(required)
        if outcome is None or outcome.result is Outcome.IRON_UNRECORDED:
            missing.append("outcome:" + required)
        if outcome is not None and not outcome.source_refs:
            missing.append("outcome-source:" + required)
        if outcome is not None and outcome.result is Outcome.IRON_FAILED:
            misses.append("outcome:" + required)
    if missing:
        flags.append("missing-material")
    if misses:
        flags.append("target-missed")
    status = (
        Status.IRON_EXERCISE_NOT_APPLICABLE
        if not applicable
        else Status.IRON_TARGET_MISSED
        if misses
        else Status.IRON_MATERIAL_MISSING
        if missing
        else Status.IRON_EXERCISE_AGED
        if aged
        else Status.IRON_WITHIN_DECLARED_TARGETS
    )
    return {
        "exercise_id": exercise.exercise_id,
        "exercise_digest": content_digest(exercise.canonical()),
        "status": status.value,
        "applicable": applicable,
        "identity_matches": identity,
        "age_days": age,
        "flags": flags,
        "missing": missing,
        "misses": misses,
        "comparisons": comparisons,
        "required_outcomes": list(scenario.required_outcomes),
        "recorded_outcomes": [o.canonical() for o in exercise.outcomes],
        "source_refs": list(exercise.source_refs),
    }


def read_recovery(
    declaration: Declaration | dict[str, Any], *, as_of: date | str
) -> dict[str, Any]:
    """Evaluate all episodes independently at an explicit calendar date."""
    review_date = _date(as_of, "as_of")
    data = _declaration_data(declaration)
    scenarios, scenario_intake = _intake(data["scenarios"], scenario_from_data, "scenario")
    exercises, exercise_intake = _intake(data["exercises"], exercise_from_data, "exercise")
    intake = scenario_intake + exercise_intake
    # An unparseable episode may conceal contrary evidence for any scenario.
    invalid_exercises = any(item["errors"] for item in exercise_intake)
    readings = []
    referenced = set()
    for index, scenario in enumerate(scenarios):
        record_intake = scenario_intake[index]
        if scenario is None:
            readings.append(
                {
                    "scenario_index": index,
                    "scenario_id": None,
                    "status": Status.IRON_UNAVAILABLE.value,
                    "scenario_digest": None,
                    "flags": ["invalid-scenario"],
                    "applicable_episode_ids": [],
                    "episodes": [],
                }
            )
            continue
        flags = list(record_intake["errors"])
        if scenario.subject_id != data["subject_id"]:
            flags.append("subject-mismatch")
        if invalid_exercises:
            flags.append("unavailable-exercise-data")
        blocked = bool(flags)
        episodes = []
        for exercise_index, exercise in enumerate(exercises):
            if exercise is not None and exercise.scenario_id == scenario.scenario_id:
                referenced.add(exercise_index)
                episodes.append(_episode(scenario, exercise, review_date, blocked))
        applicable = [e["exercise_id"] for e in episodes if e["applicable"]]
        readings.append(
            {
                "scenario_index": index,
                "scenario_id": scenario.scenario_id,
                "scenario_digest": scenario.digest,
                "status": (
                    Status.IRON_UNAVAILABLE
                    if blocked
                    else Status.IRON_EPISODES_RECORDED
                    if applicable
                    else Status.IRON_UNEXERCISED
                ).value,
                "flags": flags,
                "applicable_episode_ids": applicable,
                "episodes": episodes,
            }
        )
    return {
        "schema_version": REPORT_SCHEMA,
        "line_id": "iron_line",
        "native_version": __version__,
        "evaluator": EVALUATOR,
        "registry_version": __version__,
        "registry_digest": registry_digest(),
        "subject_id": data["subject_id"],
        "review_date": review_date.isoformat(),
        "declaration_digest": content_digest(data),
        "read_state": (
            Status.IRON_NO_SCENARIOS
            if not readings
            else Status.IRON_UNAVAILABLE
            if any(item["errors"] for item in intake)
            or any(s is not None and s.subject_id != data["subject_id"] for s in scenarios)
            else Status.IRON_DECLARATION_RECORDED
        ).value,
        "scenarios": readings,
        "intake": intake,
        "unassigned_exercises": [
            {
                "exercise_index": i,
                "exercise": e.canonical(),
                "status": Status.IRON_EXERCISE_NOT_APPLICABLE.value,
            }
            for i, e in enumerate(exercises)
            if e is not None and i not in referenced
        ],
        "scope_and_nonclaims": list(NONCLAIMS),
    }


def effective_policy() -> dict[str, Any]:
    return {
        "native_version": __version__,
        "declaration_schema": SCHEMA,
        "report_schema": REPORT_SCHEMA,
        "evaluator": EVALUATOR,
        "registry": registry_data(),
        "registry_digest": registry_digest(),
        "canonicalization": "UTF-8 sorted JSON keys; compact separators; integer-only numbers; arrays retain order",
        "invalid_rows": "retain raw rows; malformed/duplicate exercises block support for all scenarios",
        "precedence": [
            "not-applicable",
            "target-missed",
            "missing-material",
            "aged",
            "within-targets",
        ],
    }


def archive_recovery(
    declaration: Declaration | dict[str, Any], *, as_of: date | str
) -> dict[str, Any]:
    data = _declaration_data(declaration)
    report = read_recovery(data, as_of=as_of)
    body = {
        "schema_version": "iron.archive/1.0",
        "policy": effective_policy(),
        "declaration": data,
        "review_date": report["review_date"],
        "declaration_digest": content_digest(data),
        "intake": report["intake"],
        "report": report,
        "report_digest": content_digest(report),
    }
    return {**body, "archive_digest": content_digest(body)}


def _array(value, label):
    if type(value) is not list:
        raise DeclarationError(f"{label}: array required")
    return value


def _status(value):
    if type(value) is not str or value not in {item.value for item in Status}:
        raise DeclarationError("unsupported report status")


def _text_array(value, label):
    for item in _array(value, label):
        _text(item, label)


def _validate_report_shape(report):
    """Explicit native shape validation, not a replay or serialization framework."""
    _shape(
        report,
        (
            "schema_version",
            "line_id",
            "native_version",
            "evaluator",
            "registry_version",
            "registry_digest",
            "subject_id",
            "review_date",
            "declaration_digest",
            "read_state",
            "scenarios",
            "intake",
            "unassigned_exercises",
            "scope_and_nonclaims",
        ),
        "archived report",
    )
    for key, expected in (
        ("schema_version", REPORT_SCHEMA),
        ("line_id", "iron_line"),
        ("native_version", __version__),
        ("evaluator", EVALUATOR),
        ("registry_version", __version__),
        ("registry_digest", registry_digest()),
    ):
        if report[key] != expected:
            raise DeclarationError("incompatible report identity")
    _text(report["subject_id"], "subject_id")
    _date(report["review_date"], "review_date")
    _digest(report["declaration_digest"], "declaration_digest")
    _status(report["read_state"])
    _text_array(report["scope_and_nonclaims"], "scope_and_nonclaims")
    for item in _array(report["intake"], "intake"):
        _shape(item, ("kind", "index", "status", "errors", "raw"), "intake row")
        if (
            type(item["kind"]) is not str
            or item["kind"] not in ("scenario", "exercise")
            or type(item["status"]) is not str
            or item["status"] not in {s.value for s in IntakeStatus}
        ):
            raise DeclarationError("invalid intake kind/status")
        _integer(item["index"], "index")
        _text_array(item["errors"], "errors")
    for scenario in _array(report["scenarios"], "scenarios"):
        _shape(
            scenario,
            (
                "scenario_index",
                "scenario_id",
                "scenario_digest",
                "status",
                "flags",
                "applicable_episode_ids",
                "episodes",
            ),
            "scenario reading",
        )
        _integer(scenario["scenario_index"], "scenario_index")
        if scenario["scenario_id"] is not None:
            _text(scenario["scenario_id"], "scenario_id")
        if scenario["scenario_digest"] is not None:
            _digest(scenario["scenario_digest"], "scenario_digest")
        _status(scenario["status"])
        _text_array(scenario["flags"], "flags")
        _text_array(scenario["applicable_episode_ids"], "applicable_episode_ids")
        for episode in _array(scenario["episodes"], "episodes"):
            _shape(
                episode,
                (
                    "exercise_id",
                    "exercise_digest",
                    "status",
                    "applicable",
                    "identity_matches",
                    "age_days",
                    "flags",
                    "missing",
                    "misses",
                    "comparisons",
                    "required_outcomes",
                    "recorded_outcomes",
                    "source_refs",
                ),
                "episode reading",
            )
            _text(episode["exercise_id"], "exercise_id")
            _digest(episode["exercise_digest"], "exercise_digest")
            _status(episode["status"])
            if type(episode["applicable"]) is not bool or type(episode["age_days"]) is not int:
                raise DeclarationError("invalid applicability/age")
            _shape(
                episode["identity_matches"],
                ("scenario", "procedure", "environment"),
                "identity_matches",
            )
            if any(type(item) is not bool for item in episode["identity_matches"].values()):
                raise DeclarationError("identity matches must be booleans")
            for key in ("flags", "missing", "misses", "required_outcomes", "source_refs"):
                _text_array(episode[key], key)
            _shape(episode["comparisons"], ("restore", "recovery_point_gap"), "comparisons")
            for comparison in episode["comparisons"].values():
                _shape(
                    comparison,
                    ("measured_seconds", "limit_seconds", "over_limit_seconds"),
                    "comparison",
                )
                _integer(comparison["measured_seconds"], "measured_seconds", optional=True)
                _integer(comparison["limit_seconds"], "limit_seconds", optional=True)
                if (
                    comparison["over_limit_seconds"] is not None
                    and type(comparison["over_limit_seconds"]) is not int
                ):
                    raise DeclarationError("comparison delta must be signed integer or null")
            for outcome in _array(episode["recorded_outcomes"], "recorded_outcomes"):
                _shape(outcome, ("outcome_id", "result", "source_refs"), "recorded outcome")
                _text(outcome["outcome_id"], "outcome_id")
                if type(outcome["result"]) is not str or outcome["result"] not in {
                    o.value for o in Outcome
                }:
                    raise DeclarationError("unsupported recorded outcome")
                _strings(outcome["source_refs"], "source_refs")
    for item in _array(report["unassigned_exercises"], "unassigned_exercises"):
        _shape(item, ("exercise_index", "exercise", "status"), "unassigned exercise")
        _integer(item["exercise_index"], "exercise_index")
        exercise_from_data(item["exercise"])
        _status(item["status"])


def load_archive(value: str | dict[str, Any]) -> dict[str, Any]:
    """Validate container and hashes, but do not silently replay or trust truth."""
    if type(value) is str:
        value = strict_loads(value)
    archive: Any = strict_loads(canonical_json(value))
    _shape(
        archive,
        (
            "schema_version",
            "policy",
            "declaration",
            "review_date",
            "declaration_digest",
            "intake",
            "report",
            "report_digest",
            "archive_digest",
        ),
        "archive",
    )
    if archive["schema_version"] != "iron.archive/1.0" or archive["policy"] != effective_policy():
        raise DeclarationError("incompatible producing contract")
    _date(archive["review_date"], "review_date")
    _declaration_data(archive["declaration"])
    if type(archive["intake"]) is not list or type(archive["report"]) is not dict:
        raise DeclarationError("invalid archive intake/report shape")
    body = {k: v for k, v in archive.items() if k != "archive_digest"}
    if (
        archive["archive_digest"] != content_digest(body)
        or archive["declaration_digest"] != content_digest(archive["declaration"])
        or archive["report_digest"] != content_digest(archive["report"])
    ):
        raise DeclarationError("archive content identity mismatch")
    # Validate the complete supported report shape without substituting a replay.
    _validate_report_shape(archive["report"])
    if archive["review_date"] != archive["report"]["review_date"]:
        raise DeclarationError("archive review_date correspondence mismatch")
    if archive["declaration_digest"] != archive["report"]["declaration_digest"]:
        raise DeclarationError("archive declaration_digest correspondence mismatch")
    if archive["report"]["subject_id"] != archive["declaration"]["subject_id"]:
        raise DeclarationError("archive subject_id correspondence mismatch")
    if archive["intake"] != archive["report"]["intake"]:
        raise DeclarationError("archive intake correspondence mismatch")
    scenario_rows = [item["raw"] for item in archive["intake"] if item["kind"] == "scenario"]
    exercise_rows = [item["raw"] for item in archive["intake"] if item["kind"] == "exercise"]
    if (
        scenario_rows != archive["declaration"]["scenarios"]
        or exercise_rows != archive["declaration"]["exercises"]
    ):
        raise DeclarationError("archive declaration/intake correspondence mismatch")
    return archive


def replay_archive(value: str | dict[str, Any]) -> dict[str, Any]:
    archive = load_archive(value)
    expected = archive_recovery(archive["declaration"], as_of=archive["review_date"])
    if canonical_json(archive) != canonical_json(expected):
        raise DeclarationError("archive replay correspondence mismatch")
    return expected["report"]


def report_envelope(
    report: dict[str, Any],
    *,
    source_snapshot_refs: tuple[str, ...] | list[str] = (),
) -> dict[str, Any]:
    """Export a detached complete report reproduced under this native contract."""
    if type(report) is not dict:
        raise DeclarationError("report must be a complete native report")
    # The report contains every original row in intake, enabling exact validation.
    try:
        scenarios = [item["raw"] for item in report["intake"] if item["kind"] == "scenario"]
        exercises = [item["raw"] for item in report["intake"] if item["kind"] == "exercise"]
        expected = read_recovery(
            {
                "schema_version": SCHEMA,
                "subject_id": report["subject_id"],
                "scenarios": scenarios,
                "exercises": exercises,
            },
            as_of=report["review_date"],
        )
    except (KeyError, TypeError) as exc:
        raise DeclarationError("invalid report shape") from exc
    if canonical_json(expected) != canonical_json(report):
        raise DeclarationError("report does not correspond to this instrument")
    refs = _strings(source_snapshot_refs, "source_snapshot_refs")
    # Common-envelope digests are bare hex; native archives retain tagged identities.
    return {
        "schema_version": "line.report-envelope/1.0",
        "line_id": "iron_line",
        "subject_id": expected["subject_id"],
        "review_date": expected["review_date"],
        "registry_version": expected["registry_version"],
        "registry_digest": expected["registry_digest"].removeprefix("sha256:"),
        "native_status": {
            "read_state": expected["read_state"],
            "scenarios": expected["scenarios"],
            "unassigned_exercises": expected["unassigned_exercises"],
            "intake": expected["intake"],
        },
        "report_ref": content_digest(expected).removeprefix("sha256:"),
        "source_snapshot_refs": list(refs),
        "scope_and_nonclaims": expected["scope_and_nonclaims"],
    }
