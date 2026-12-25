"""Public typed intake and content-valid hostile archive boundaries."""

from copy import deepcopy
from dataclasses import replace
from datetime import date
import sys

import pytest

from iron_line import (
    Declaration,
    DeclarationError,
    OutcomeResult,
    archive_recovery,
    content_digest,
    canonical_json,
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


@pytest.mark.parametrize("kind", ["scenario", "exercise"])
def test_archive_declaration_rows_must_match_intake_raw(kind):
    selected = scenario()
    archive = archive_recovery(
        Declaration(selected.subject_id, (selected,), (exercise(selected),)), as_of="2026-10-20"
    )
    altered = deepcopy(archive)
    if kind == "scenario":
        altered["declaration"]["scenarios"][0]["max_restore_seconds"] = 1
    else:
        altered["declaration"]["exercises"][0]["restore_seconds"] = 1
    altered["declaration_digest"] = content_digest(altered["declaration"])
    altered["report"]["declaration_digest"] = altered["declaration_digest"]
    altered["report_digest"] = content_digest(altered["report"])
    altered["archive_digest"] = content_digest(
        {k: v for k, v in altered.items() if k != "archive_digest"}
    )
    with pytest.raises(DeclarationError, match="declaration/intake correspondence"):
        load_archive(altered)


def test_archive_metadata_requires_exact_correspondence():
    selected = scenario()
    archive = archive_recovery(
        Declaration(selected.subject_id, (selected,), (exercise(selected),)), as_of="2026-10-20"
    )
    altered = deepcopy(archive)
    altered["review_date"] = "2026-10-21"
    altered["archive_digest"] = content_digest(
        {k: v for k, v in altered.items() if k != "archive_digest"}
    )
    with pytest.raises(DeclarationError, match="review_date correspondence"):
        load_archive(altered)
    altered = deepcopy(archive)
    altered["report"]["declaration_digest"] = "sha256:" + "0" * 64
    altered["report_digest"] = content_digest(altered["report"])
    altered["archive_digest"] = content_digest(
        {k: v for k, v in altered.items() if k != "archive_digest"}
    )
    with pytest.raises(DeclarationError, match="declaration_digest correspondence"):
        load_archive(altered)
    altered = deepcopy(archive)
    altered["report"]["subject_id"] = "synthetic:other"
    altered["report_digest"] = content_digest(altered["report"])
    altered["archive_digest"] = content_digest(
        {k: v for k, v in altered.items() if k != "archive_digest"}
    )
    with pytest.raises(DeclarationError, match="subject_id correspondence"):
        load_archive(altered)


@pytest.mark.parametrize("negative", [False, True])
def test_integer_tokens_beyond_the_host_digit_limit_remain_exact(negative):
    limit = getattr(sys, "get_int_max_str_digits", lambda: None)()
    magnitude = 10**5000
    value = -magnitude if negative else magnitude
    token = ("-" if negative else "") + "1" + "0" * 5000
    assert canonical_json({"value": value}) == '{"value":' + token + "}"
    assert strict_loads(token) == value
    assert strict_loads(canonical_json([value, None, True])) == [value, None, True]
    assert getattr(sys, "get_int_max_str_digits", lambda: None)() == limit


def test_large_target_comparisons_survive_complete_archive_replay():
    target = 10**5000
    selected = scenario(max_restore_seconds=target)
    declaration = Declaration(
        selected.subject_id,
        (selected,),
        (
            exercise(selected, exercise_id="miss", restore_seconds=target + 1),
            exercise(selected, exercise_id="margin", restore_seconds=target - 1),
        ),
    )
    archive = archive_recovery(declaration, as_of="2026-10-20")
    restored = load_archive(strict_loads(canonical_json(archive)))
    report = replay_archive(restored)
    episodes = report["scenarios"][0]["episodes"]
    assert [row["status"] for row in episodes] == [
        "IRON_TARGET_MISSED",
        "IRON_WITHIN_DECLARED_TARGETS",
    ]
    assert [row["comparisons"]["restore"]["over_limit_seconds"] for row in episodes] == [1, -1]
    assert report["intake"][0]["raw"]["max_restore_seconds"] == target
    assert report_envelope(report)["report_ref"] == content_digest(report)[7:]
