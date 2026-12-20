"""Grimoire's sheet engine, loaded for the pathfinder-2e and starfinder-2e tests.

Grimoire is not a dependency of this repository. The `grimoire-contract` CI
job sets `GRIMOIRE_PATH` to its Grimoire checkout and `REQUIRE_GRIMOIRE=true`,
so there a missing engine fails the run; anywhere else the tests that import
this module skip. `GRIMOIRE_SRC` is accepted as another name for the path.

`load_sheet` validates a sheet the way Grimoire installs it - its layout and
stylesheet files read in - so a `<g-action>` naming an unknown action, or a
prompt that reads an unknown name, fails here as it would at install.
"""
# Governing: SPEC-0016 REQ "Install-Time Validation", REQ "Format Support for Prompts and Actions", ADR-0009
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SHEETS = {
    "pathfinder-2e": REPO / "character-sheets" / "pathfinder-2e",
    "starfinder-2e": REPO / "character-sheets" / "starfinder-2e",
}

_path = os.environ.get("GRIMOIRE_PATH") or os.environ.get("GRIMOIRE_SRC")
if _path:
    sys.path.insert(0, _path)
try:
    from backend.services.characters import schema as svc  # noqa: E402
except ImportError:
    if os.environ.get("REQUIRE_GRIMOIRE", "").lower() == "true":
        raise
    pytest.skip(
        "needs Grimoire's sheet engine: set GRIMOIRE_PATH to a Grimoire checkout"
        " (the grimoire-contract job does)",
        allow_module_level=True,
    )

_FILES = (
    ("layout_file", "layout_html"),
    ("styles_file", "styles"),
    ("mobile_layout_file", "mobile_layout_html"),
    ("mobile_styles_file", "mobile_styles"),
)


def raw_sheet(sheet_id: str) -> dict:
    """The sheet's JSON, as committed."""
    folder = SHEETS[sheet_id]
    return json.loads((folder / f"{sheet_id}.json").read_text(encoding="utf-8"))


def load_sheet(sheet_id: str) -> dict:
    """The sheet validated by Grimoire, with its layout and style files inlined."""
    folder = SHEETS[sheet_id]
    raw = raw_sheet(sheet_id)
    raw.pop("$schema", None)
    for pointer, key in _FILES:
        name = raw.pop(pointer, None)
        if name:
            raw[key] = (folder / name).read_text(encoding="utf-8")
    return svc.validate_schema(raw, scope="gc-test")


def computed(sheet: dict, data: dict, entries: dict | None = None) -> dict:
    """The sheet's computed values for a character's stored data."""
    return svc.compute_values(sheet, data, entries)


def warnings(sheet: dict, data: dict, entries: dict | None = None) -> list[str]:
    """The messages of every validator that fires."""
    return [found["message"] for found in svc.run_validators(sheet, data, entries)]


def evaluate(source: str, context: dict):
    """Evaluate one formula against a context, as Grimoire does."""
    from backend.services.characters.expressions import evaluate as _evaluate

    return _evaluate(source, context)


def run_validators(sheet: dict, data: dict, entries: dict | None = None) -> list[dict]:
    """Every validator that fires, with its message and severity."""
    return svc.run_validators(sheet, data, entries)
