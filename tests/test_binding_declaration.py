"""The prepared line_set binding declaration: parseable and matching registry."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECLARATION = ROOT / "data" / "binding_declaration.json"


def test_binding_declaration_parses() -> None:
    payload = json.loads(DECLARATION.read_text(encoding="utf-8"))
    assert isinstance(payload, dict)


def test_binding_declaration_matches_line_set_registry() -> None:
    payload = json.loads(DECLARATION.read_text(encoding="utf-8"))
    assert payload == {
        "id": "iron_line",
        "color": "iron",
        "question": (
            "What recovery is documented for this named disruption, and which declared "
            "targets are supported or missed by its recorded exercise?"
        ),
        "job": "Scenario-bound comparisons of recorded recovery exercises with declared targets",
        "must_not_become": (
            "A readiness score, uptime warranty, recovery guarantee, or clearance of refusal "
            "or missing consent"
        ),
        "opus_stage": None,
        "working_position": None,
        "package_name": "iron_line",
        "registry_noun": "recovery requirements",
        "verdict_noun": "scenario and episode target status",
    }


def test_binding_declaration_has_line_entry_kwargs() -> None:
    payload = json.loads(DECLARATION.read_text(encoding="utf-8"))
    required = {
        "id",
        "color",
        "question",
        "job",
        "must_not_become",
        "opus_stage",
        "working_position",
        "package_name",
        "registry_noun",
        "verdict_noun",
    }
    assert required == frozenset(payload)
