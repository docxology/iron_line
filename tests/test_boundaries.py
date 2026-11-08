"""Public typed intake and content-valid hostile archive boundaries."""

from copy import deepcopy
from dataclasses import replace
from datetime import date

import pytest

from iron_line import (
    Declaration,
    DeclarationError,
    OutcomeResult,
    archive_recovery,
    content_digest,
    exercise_from_data,
    load_archive,
    read_recovery,
    replay_archive,
    report_envelope,
    strict_loads,
)
from test_recovery import scenario, exercise


@pytest.mark.parametrize(
    "changes",
    [
        {"subject_id": " "},
        {"procedure_digest": "0" * 64},
        {"required_outcomes": ()},
        {"required_outcomes": ("same", "same")},
        {"source_refs": []},
    ],
)
def test_typed_scenario_rejects_ambiguous_identity_and_arrays(changes):
    with pytest.raises(DeclarationError):
        scenario(**changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"performed_on": "2026-10-20"},
        {"outcomes": []},
        {"outcomes": (None,)},
        {"source_refs": []},
    ],
)
def test_typed_exercise_does_not_coerce_record_shapes(changes):
    with pytest.raises(DeclarationError):
        exercise(scenario(), **changes)


def test_duplicate_outcomes_and_wrong_enum_rejected():
    selected = scenario()
    recorded = exercise(selected)
    with pytest.raises(DeclarationError):
        replace(recorded, outcomes=(recorded.outcomes[0],) * 2)
    with pytest.raises(DeclarationError):
        OutcomeResult("manifest", "IRON_MET", ())
    for scenarios, exercises in (([], ()), ((), []), ((None,), ()), ((), (None,))):
        with pytest.raises(DeclarationError):
            Declaration("synthetic:service", scenarios, exercises)


@pytest.mark.parametrize("value", [None, b"{}", {}])
def test_json_parser_requires_text(value):
    with pytest.raises(DeclarationError):
        strict_loads(value)


@pytest.mark.parametrize("day", ["2026-2-01", "2026-02-30", True])
def test_review_date_is_exact_calendar_date(day):
    with pytest.raises(DeclarationError):
        read_recovery(Declaration("synthetic:service", (), ()), as_of=day)


def test_date_object_and_unknown_episode_archive_roundtrip():
    selected = scenario()
    declaration = Declaration(
        selected.subject_id, (selected,), (exercise(selected, scenario_id="unassigned"),)
    )
    archive = archive_recovery(declaration, as_of=date(2026, 10, 20))
    report = replay_archive(archive)
    assert len(report["unassigned_exercises"]) == 1
    assert (
        report_envelope(report)["native_status"]["unassigned_exercises"]
        == report["unassigned_exercises"]
    )


@pytest.mark.parametrize("value", [None, {}, {"intake": None}, {"intake": []}])
def test_envelope_requires_complete_report(value):
    with pytest.raises(DeclarationError):
        report_envelope(value)


@pytest.mark.parametrize(
    "changes",
    [
        {"outcomes": {}},
        {"outcomes": [{"outcome_id": "x", "result": "UNKNOWN", "source_refs": []}]},
        {"source_refs": "reference"},
    ],
)
def test_raw_exercise_rejects_invalid_outcome_vocabulary_and_collections(changes):
    row = exercise(scenario()).canonical()
    row.update(changes)
    with pytest.raises(DeclarationError):
        exercise_from_data(row)


@pytest.mark.parametrize(
    "path,value",
    [
        (("read_state",), "READY"),
        (("line_id",), "other_line"),
        (("intake", 0, "kind"), "other"),
        (("scenarios", 0, "episodes", 0, "applicable"), 1),
        (("scenarios", 0, "episodes", 0, "identity_matches", "scenario"), "true"),
        (("scenarios", 0, "episodes", 0, "comparisons", "restore", "over_limit_seconds"), "0"),
        (("scenarios", 0, "episodes", 0, "recorded_outcomes", 0, "result"), "UNKNOWN"),
    ],
)
def test_content_valid_archive_still_enforces_report_shapes(path, value):
    selected = scenario()
    archive = archive_recovery(
        Declaration(selected.subject_id, (selected,), (exercise(selected),)), as_of="2026-10-20"
    )
    cursor = archive["report"]
    for key in path[:-1]:
        cursor = cursor[key]
    cursor[path[-1]] = value
    archive["report_digest"] = content_digest(archive["report"])
    archive["archive_digest"] = content_digest(
        {k: v for k, v in archive.items() if k != "archive_digest"}
    )
    with pytest.raises(DeclarationError):
        load_archive(archive)


def test_archive_intake_requires_exact_correspondence():
    selected = scenario()
    archive = archive_recovery(
        Declaration(selected.subject_id, (selected,), (exercise(selected),)), as_of="2026-10-20"
    )
    altered = deepcopy(archive)
    altered["intake"] = []
    altered["archive_digest"] = content_digest(
        {k: v for k, v in altered.items() if k != "archive_digest"}
    )
    with pytest.raises(DeclarationError, match="intake correspondence"):
        load_archive(altered)
    altered = deepcopy(archive)
    altered["intake"] = None
    with pytest.raises(DeclarationError, match="intake/report shape"):
        load_archive(altered)
