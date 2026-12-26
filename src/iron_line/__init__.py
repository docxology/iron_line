"""Iron 0.2.2: documented recovery, not recovery certification."""

__version__ = "0.2.2"

from .core import (
    Declaration,
    DeclarationError,
    Exercise,
    IntakeStatus,
    Outcome,
    OutcomeResult,
    Requirement,
    Scenario,
    Status,
    IRON_REQUIREMENTS,
    NONCLAIMS,
    archive_recovery,
    canonical_json,
    content_digest,
    effective_policy,
    exercise_from_data,
    load_archive,
    read_recovery,
    registry_digest,
    replay_archive,
    report_envelope,
    scenario_from_data,
    strict_loads,
)

LINE_SET_BINDING = {
    "schema": "line-set-binding/1",
    "vocabulary_enums": ("Outcome", "Status", "IntakeStatus"),
    "registry": "IRON_REQUIREMENTS",
    "digest": "registry_digest",
}

__all__ = [
    "__version__",
    "Declaration",
    "DeclarationError",
    "Exercise",
    "IntakeStatus",
    "Outcome",
    "OutcomeResult",
    "Requirement",
    "Scenario",
    "Status",
    "IRON_REQUIREMENTS",
    "NONCLAIMS",
    "LINE_SET_BINDING",
    "archive_recovery",
    "canonical_json",
    "content_digest",
    "effective_policy",
    "exercise_from_data",
    "load_archive",
    "read_recovery",
    "registry_digest",
    "replay_archive",
    "report_envelope",
    "scenario_from_data",
    "strict_loads",
]
