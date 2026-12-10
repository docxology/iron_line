"""Consumer-visible comparisons, intake, correspondence and CLI behavior."""

from copy import deepcopy
from dataclasses import replace
from datetime import date
import hashlib
import json
import re
import subprocess
import sys

import pytest

from iron_line import (
    Declaration,
    DeclarationError,
    Exercise,
    Outcome,
    OutcomeResult,
    Scenario,
    archive_recovery,
    canonical_json,
    content_digest,
    load_archive,
    read_recovery,
    replay_archive,
    report_envelope,
    strict_loads,
)


def scenario(**changes):
    values = dict(
        subject_id="synthetic:service",
        scenario_id="store-loss",
        disruption="Selected store unavailable",
        restored_condition="Selected document readable and manifest matches",
        procedure_ref="synthetic:procedure",
        procedure_digest=content_digest({"procedure": "restore selected manifest"}),
        environment_ref="synthetic:environment",
        environment_digest=content_digest({"environment": "isolated exercise"}),
        max_restore_seconds=1800,
        max_recovery_point_gap_seconds=900,
        required_outcomes=("manifest", "readable"),
        review_window_days=30,
        source_refs=("synthetic:scenario",),
    )
    return Scenario(**{**values, **changes})


def exercise(s, **changes):
    values = dict(
        exercise_id="episode-A",
        scenario_id=s.scenario_id,
        scenario_digest=s.digest,
        procedure_digest=s.procedure_digest,
        environment_ref=s.environment_ref,
        environment_digest=s.environment_digest,
        performed_on=date(2026, 10, 19),
        restore_seconds=1200,
        recovery_point_gap_seconds=600,
        outcomes=tuple(
            OutcomeResult(i, Outcome.IRON_MET, ("synthetic:observation:" + i,))
            for i in s.required_outcomes
        ),
        source_refs=("synthetic:episode",),
    )
    return Exercise(**{**values, **changes})


def reading(s=None, episodes=None, *, as_of="2026-10-20"):
    s = s or scenario()
    if episodes is None:
        episodes = (exercise(s),)
    return read_recovery(Declaration(s.subject_id, (s,), tuple(episodes)), as_of=as_of)


def episode(report, index=0):
    return report["scenarios"][0]["episodes"][index]


def test_recorded_comparisons_and_exact_limits():
    s = scenario()
    r = episode(reading(s, (exercise(s, restore_seconds=1800, recovery_point_gap_seconds=900),)))
    assert r["status"] == "IRON_WITHIN_DECLARED_TARGETS"
    assert r["comparisons"]["restore"]["over_limit_seconds"] == 0
    r = episode(reading(s, (exercise(s, restore_seconds=2400),)))
    assert r["status"] == "IRON_TARGET_MISSED"
    assert r["comparisons"]["restore"]["over_limit_seconds"] == 600
    assert r["comparisons"]["recovery_point_gap"]["over_limit_seconds"] == -300


@pytest.mark.parametrize(
    "days,status", [(30, "IRON_WITHIN_DECLARED_TARGETS"), (31, "IRON_EXERCISE_AGED")]
)
def test_age_boundary(days, status):
    from datetime import timedelta

    s = scenario()
    e = exercise(s, performed_on=date(2026, 10, 20) - timedelta(days=days))
    assert episode(reading(s, (e,)))["status"] == status


def test_future_record_cannot_support_current_scenario():
    s = scenario()
    report = reading(s, (exercise(s, performed_on=date(2026, 10, 21)),))
    assert report["scenarios"][0]["status"] == "IRON_UNEXERCISED"
    assert "future-exercise" in episode(report)["flags"]
    assert not episode(report)["applicable"]


@pytest.mark.parametrize(
    "change", ["scenario", "procedure", "environment", "environment-ref", "target"]
)
def test_identity_mismatch_keeps_record_without_inheriting_success(change):
    s = scenario()
    e = exercise(s)
    if change == "scenario":
        e = replace(e, scenario_digest=content_digest({"other": "scenario"}))
    elif change == "procedure":
        e = replace(e, procedure_digest=content_digest({"other": "procedure"}))
    elif change == "environment":
        e = replace(e, environment_digest=content_digest({"other": "environment"}))
    elif change == "environment-ref":
        e = replace(e, environment_ref="synthetic:another-environment")
    else:
        s = replace(s, max_restore_seconds=1201)
    report = reading(s, (e,))
    assert report["scenarios"][0]["status"] == "IRON_UNEXERCISED"
    assert episode(report)["status"] == "IRON_EXERCISE_NOT_APPLICABLE"


def test_miss_keeps_missing_and_aged_flags():
    s = scenario()
    outcomes = (OutcomeResult("manifest", Outcome.IRON_FAILED, ()),)
    e = exercise(s, performed_on=date(2026, 9, 1), restore_seconds=None, outcomes=outcomes)
    r = episode(reading(s, (e,)))
    assert r["status"] == "IRON_TARGET_MISSED"
    assert set(r["flags"]) >= {"aged", "missing-material", "target-missed"}
    assert "outcome:readable" in r["missing"]
    assert "outcome-source:manifest" in r["missing"]


@pytest.mark.parametrize("field", ["max_restore_seconds", "max_recovery_point_gap_seconds"])
def test_unrecorded_target_is_not_zero_or_success(field):
    s = scenario(**{field: None})
    assert episode(reading(s))["status"] == "IRON_MATERIAL_MISSING"


@pytest.mark.parametrize("field", ["restore_seconds", "recovery_point_gap_seconds"])
def test_unrecorded_measurement_prevents_positive_comparison(field):
    s = scenario()
    assert episode(reading(s, (exercise(s, **{field: None}),)))["status"] == "IRON_MATERIAL_MISSING"


def test_missing_references_and_outcomes_prevent_positive_status():
    s = scenario(source_refs=())
    e = exercise(s, outcomes=(), source_refs=())
    r = episode(reading(s, (e,)))
    assert r["status"] == "IRON_MATERIAL_MISSING"
    assert set(r["missing"]) >= {
        "scenario:source-refs",
        "exercise:source-refs",
        "outcome:manifest",
        "outcome:readable",
    }


def test_no_metric_merging_and_no_erasure_by_later_good_episode():
    s = scenario()
    episodes = (
        exercise(s, exercise_id="slow", restore_seconds=2400),
        exercise(s, exercise_id="gap-miss", recovery_point_gap_seconds=901),
        exercise(s, exercise_id="later-good", performed_on=date(2026, 10, 20)),
    )
    report = reading(s, episodes)
    result = report["scenarios"][0]
    assert result["status"] == "IRON_EPISODES_RECORDED"
    assert [r["status"] for r in result["episodes"]] == [
        "IRON_TARGET_MISSED",
        "IRON_TARGET_MISSED",
        "IRON_WITHIN_DECLARED_TARGETS",
    ]
    assert result["applicable_episode_ids"] == ["slow", "gap-miss", "later-good"]


def test_incomplete_episodes_cannot_combine_into_success():
    s = scenario()
    declaration = Declaration(
        s.subject_id,
        (s,),
        (
            exercise(s, exercise_id="duration-only", recovery_point_gap_seconds=None),
            exercise(s, exercise_id="gap-only", restore_seconds=None),
        ),
    )
    archive = archive_recovery(declaration, as_of="2026-10-20")
    replayed = replay_archive(strict_loads(canonical_json(archive)))
    assert replayed == reading(s, declaration.exercises)
    envelope = strict_loads(canonical_json(report_envelope(replayed)))
    assert envelope["schema_version"] == "line.report-envelope/1.0"
    assert envelope["report_ref"] == content_digest(replayed).removeprefix("sha256:")
    transported = envelope["native_status"]["scenarios"][0]["episodes"]
    assert [e["exercise_id"] for e in transported] == ["duration-only", "gap-only"]
    assert [e["status"] for e in transported] == ["IRON_MATERIAL_MISSING"] * 2
    assert [
        (
            e["comparisons"]["restore"]["measured_seconds"],
            e["comparisons"]["recovery_point_gap"]["measured_seconds"],
        )
        for e in transported
    ] == [(1200, None), (None, 600)]


def test_no_scenarios_and_no_exercises_never_create_success():
    report = read_recovery(Declaration("synthetic:service", (), ()), as_of="2026-10-20")
    assert report["read_state"] == "IRON_NO_SCENARIOS"
    assert reading(episodes=())["scenarios"][0]["status"] == "IRON_UNEXERCISED"


@pytest.mark.parametrize("value", [True, False, 1.0, -1, "10"])
def test_typed_durations_targets_and_windows_do_not_coerce(value):
    s = scenario()
    with pytest.raises(DeclarationError):
        exercise(s, restore_seconds=value)
    with pytest.raises(DeclarationError):
        scenario(max_restore_seconds=value)
    with pytest.raises(DeclarationError):
        scenario(review_window_days=value)


def test_malformed_row_is_retained_and_cannot_hide_contrary_evidence():
    s = scenario()
    raw = Declaration(s.subject_id, (s,), (exercise(s),)).canonical()
    raw["exercises"].append({"exercise_id": "bad", "restore_seconds": True})
    report = read_recovery(raw, as_of="2026-10-20")
    assert report["intake"][-1]["raw"] == raw["exercises"][-1]
    assert report["intake"][-1]["status"] == "IRON_RETAINED_UNAVAILABLE"
    assert episode(report)["status"] == "IRON_MATERIAL_MISSING"
    raw["exercises"][0]["restore_seconds"] = 2400
    assert episode(read_recovery(raw, as_of="2026-10-20"))["status"] == "IRON_TARGET_MISSED"


def test_all_invalid_and_duplicate_rows_remain_visible():
    s = scenario()
    raw = Declaration(s.subject_id, (s,), (exercise(s),)).canonical()
    raw["exercises"].append(deepcopy(raw["exercises"][0]))
    report = read_recovery(raw, as_of="2026-10-20")
    assert len(report["scenarios"][0]["episodes"]) == 2
    assert all(e["status"] == "IRON_MATERIAL_MISSING" for e in report["scenarios"][0]["episodes"])
    assert all(i["errors"] for i in report["intake"] if i["kind"] == "exercise")
    raw["scenarios"] = [False]
    raw["exercises"] = [None]
    report = read_recovery(raw, as_of="2026-10-20")
    assert report["scenarios"][0]["status"] == "IRON_UNAVAILABLE"
    assert len(report["intake"]) == 2


def test_subject_mismatch_duplicate_scenarios_and_unknown_episode_block_support():
    s = scenario()
    raw = Declaration(
        "synthetic:different-subject", (s, s), (exercise(s, scenario_id="unknown"),)
    ).canonical()
    report = read_recovery(raw, as_of="2026-10-20")
    assert all(r["status"] == "IRON_UNAVAILABLE" for r in report["scenarios"])
    assert len(report["unassigned_exercises"]) == 1


@pytest.mark.parametrize(
    "text", ['{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":1.0}', '"\\ud800"']
)
def test_strict_json_rejects_ambiguous_or_non_utf8_values(text):
    with pytest.raises(DeclarationError):
        strict_loads(text)


def test_unicode_round_trip_archive_and_complete_replay():
    s = scenario(disruption="Défaillance — 数据")
    declaration = Declaration(s.subject_id, (s,), (exercise(s),))
    archive = archive_recovery(declaration, as_of="2026-10-20")
    restored = load_archive(canonical_json(archive))
    assert replay_archive(restored) == reading(s)
    assert "数据" in canonical_json(restored)


@pytest.mark.parametrize("surface", ["metric", "status", "intake", "date", "policy", "digest"])
def test_archive_tampering_is_rejected(surface):
    s = scenario()
    archive = archive_recovery(Declaration(s.subject_id, (s,), (exercise(s),)), as_of="2026-10-20")
    if surface == "metric":
        archive["declaration"]["exercises"][0]["restore_seconds"] = 0
    elif surface == "status":
        archive["report"]["scenarios"][0]["episodes"][0]["status"] = "IRON_TARGET_MISSED"
    elif surface == "intake":
        archive["intake"] = []
    elif surface == "date":
        archive["review_date"] = "2026-10-21"
    elif surface == "policy":
        archive["policy"]["evaluator"] = "other/2"
    else:
        archive["report_digest"] = content_digest({})
    with pytest.raises(DeclarationError):
        replay_archive(archive)


def test_re_signed_favorable_report_fails_full_correspondence():
    s = scenario()
    archive = archive_recovery(
        Declaration(s.subject_id, (s,), (exercise(s, restore_seconds=2400),)), as_of="2026-10-20"
    )
    archive["report"]["scenarios"][0]["episodes"][0]["status"] = "IRON_WITHIN_DECLARED_TARGETS"
    archive["report_digest"] = content_digest(archive["report"])
    archive["archive_digest"] = content_digest(
        {k: v for k, v in archive.items() if k != "archive_digest"}
    )
    load_archive(archive)  # A content-valid container is not a verified calculation.
    with pytest.raises(DeclarationError, match="correspondence"):
        replay_archive(archive)


def test_envelope_binds_complete_report_and_refuses_favorable_substitution():
    report = reading()
    envelope = report_envelope(report)
    canonical_bytes = json.dumps(
        report, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    assert envelope["report_ref"] == hashlib.sha256(canonical_bytes).hexdigest()
    assert re.fullmatch(r"[0-9a-f]{64}", envelope["registry_digest"])
    altered = deepcopy(report)
    altered["line_id"] = "silver_line"
    with pytest.raises(DeclarationError):
        report_envelope(altered)
    altered = deepcopy(report)
    altered["scenarios"][0]["episodes"][0]["status"] = "IRON_TARGET_MISSED"
    with pytest.raises(DeclarationError):
        report_envelope(altered)


@pytest.mark.parametrize(
    "path",
    [
        ("scenarios", 0, "episodes", 0, "status"),
        ("scenarios", 0, "episodes", 0, "comparisons", "restore", "measured_seconds"),
        ("scenarios", 0, "episodes", 0, "recorded_outcomes", 0, "source_refs"),
        ("scenarios", 0, "episodes", 0, "flags"),
        ("scenarios", 1, "flags"),
        ("intake", 1, "raw", "opaque", "items"),
        ("intake", 1, "errors"),
        ("intake", 2, "raw", "outcomes", 0, "source_refs"),
        ("intake", 4, "raw", "opaque", "items"),
        ("intake", 4, "errors"),
        ("unassigned_exercises", 0, "exercise", "outcomes", 0, "source_refs"),
        ("scope_and_nonclaims",),
    ],
)
def test_envelope_owns_all_nested_transport_values_in_both_directions(path):
    s = scenario()
    raw = Declaration(
        s.subject_id,
        (s,),
        (
            exercise(s, restore_seconds=2400),
            exercise(s, exercise_id="unassigned", scenario_id="unknown"),
        ),
    ).canonical()
    raw["scenarios"].append({"opaque": {"items": ["retained"]}})
    raw["exercises"].append({"opaque": {"items": ["retained exercise"]}})
    report = read_recovery(raw, as_of="2026-10-20")
    original = deepcopy(report)
    envelope = report_envelope(report)
    exported = canonical_json(envelope)

    def replace_value(root):
        for part in path[:-1]:
            root = root[part]
        root[path[-1]] = ["caller mutation"]

    replace_value(report)
    assert canonical_json(envelope) == exported
    assert envelope["report_ref"] == content_digest(original).removeprefix("sha256:")

    report = deepcopy(original)
    envelope = report_envelope(report)
    target = envelope if path[0] == "scope_and_nonclaims" else envelope["native_status"]
    replace_value(target)
    assert report == original
    # Mutating a transported value cannot alter a later independent export.
    assert canonical_json(report_envelope(report)) == exported


def test_only_required_outcome_failures_are_misses_but_all_outcomes_survive():
    s = scenario()
    extra = OutcomeResult("additional-check", Outcome.IRON_FAILED, ("record:additional",))
    e = exercise(s)
    report = reading(s, (replace(e, outcomes=e.outcomes + (extra,)),))
    result = episode(report)
    assert result["status"] == "IRON_WITHIN_DECLARED_TARGETS"
    assert result["misses"] == []
    assert extra.canonical() in result["recorded_outcomes"]
    required_failure = replace(e.outcomes[0], result=Outcome.IRON_FAILED)
    failed = episode(reading(s, (replace(e, outcomes=(required_failure,) + e.outcomes[1:]),)))
    assert failed["status"] == "IRON_TARGET_MISSED"
    assert "outcome:" + required_failure.outcome_id in failed["misses"]


def test_envelope_distinguishes_no_scenarios_from_unavailable_scenario():
    empty = read_recovery(Declaration("synthetic:service", (), ()), as_of="2026-10-20")
    invalid = read_recovery(
        {
            "schema_version": "iron.declaration/1.0",
            "subject_id": "synthetic:service",
            "scenarios": [None],
            "exercises": [],
        },
        as_of="2026-10-20",
    )
    assert report_envelope(empty)["native_status"] != report_envelope(invalid)["native_status"]


def test_cli_reports_archives_replays_and_rejects_bad_json(tmp_path):
    s = scenario()
    source = tmp_path / "input.json"
    source.write_text(
        canonical_json(
            Declaration(s.subject_id, (s,), (exercise(s, restore_seconds=2400),)).canonical()
        ),
        encoding="utf-8",
    )
    command = [sys.executable, "-m", "iron_line"]
    result = subprocess.run(
        command + ["report", str(source), "--as-of", "2026-10-20"], capture_output=True, text=True
    )
    assert result.returncode == 0
    assert episode(json.loads(result.stdout))["status"] == "IRON_TARGET_MISSED"
    archive_path = tmp_path / "archive.json"
    result = subprocess.run(
        command + ["archive", str(source), "--as-of", "2026-10-20", "--output", str(archive_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    result = subprocess.run(command + ["replay", str(archive_path)], capture_output=True, text=True)
    assert result.returncode == 0
    assert episode(json.loads(result.stdout))["status"] == "IRON_TARGET_MISSED"
    source.write_text('{"subject_id":"x","subject_id":"y"}', encoding="utf-8")
    result = subprocess.run(
        command + ["report", str(source), "--as-of", "2026-10-20"], capture_output=True, text=True
    )
    assert result.returncode == 2
    assert not result.stdout


def test_zero_second_targets_and_zero_day_window_have_exact_boundaries():
    s = scenario(max_restore_seconds=0, max_recovery_point_gap_seconds=0, review_window_days=0)
    e = exercise(
        s, restore_seconds=0, recovery_point_gap_seconds=0, performed_on=date(2026, 10, 20)
    )
    assert episode(reading(s, (e,)))["status"] == "IRON_WITHIN_DECLARED_TARGETS"
    assert episode(reading(s, (e,), as_of="2026-10-21"))["status"] == "IRON_EXERCISE_AGED"
    assert episode(reading(s, (replace(e, restore_seconds=1),)))["status"] == "IRON_TARGET_MISSED"


def test_unrecorded_outcome_and_unrelated_extra_outcome_do_not_fill_requirement():
    s = scenario()
    e = exercise(
        s,
        outcomes=(
            OutcomeResult("manifest", Outcome.IRON_UNRECORDED, ("synthetic:note",)),
            OutcomeResult("different", Outcome.IRON_MET, ("synthetic:other",)),
        ),
    )
    result = episode(reading(s, (e,)))
    assert result["status"] == "IRON_MATERIAL_MISSING"
    assert set(result["missing"]) >= {"outcome:manifest", "outcome:readable"}


@pytest.mark.parametrize(
    "change",
    [
        {"schema_version": "iron.declaration/2.0"},
        {"scenarios": {}},
        {"unexpected": "field"},
    ],
)
def test_unsupported_top_level_configuration_is_explicit_rejection(change):
    s = scenario()
    raw = Declaration(s.subject_id, (s,), ()).canonical()
    raw.update(change)
    with pytest.raises(DeclarationError):
        read_recovery(raw, as_of="2026-10-20")


def test_typed_and_raw_malformed_unicode_are_explicit_rejections():
    with pytest.raises(DeclarationError):
        scenario(disruption="\ud800")
    s = scenario()
    raw = Declaration(s.subject_id, (s,), ()).canonical()
    raw["scenarios"][0]["disruption"] = "\ud800"
    with pytest.raises(DeclarationError):
        read_recovery(raw, as_of="2026-10-20")


def test_loader_rejects_re_signed_malformed_nested_report_shape():
    s = scenario()
    archive = archive_recovery(Declaration(s.subject_id, (s,), (exercise(s),)), as_of="2026-10-20")
    archive["report"]["scenarios"][0]["episodes"] = {}
    archive["report_digest"] = content_digest(archive["report"])
    archive["archive_digest"] = content_digest(
        {k: v for k, v in archive.items() if k != "archive_digest"}
    )
    with pytest.raises(DeclarationError):
        load_archive(archive)
