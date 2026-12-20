"""The pathfinder-2e and starfinder-2e sheets, installed with Grimoire's own validator.

Grimoire's contract tests check that every community sheet installs. These
tests go further for the two sheets SPEC-0016 extends: the sheet installs with
its layouts read in, and it declares what the creator and checker rely on.
The install test skips without Grimoire's engine (see `pf2e_sheet_engine`);
the schema tests always run.
"""
# Governing: SPEC-0016 REQ "Install-Time Validation", REQ "Format Support for Prompts and Actions", ADR-0009
import json
from pathlib import Path

import jsonschema
import pytest

REPO = Path(__file__).resolve().parents[2]
SHEETS = {
    "pathfinder-2e": REPO / "character-sheets" / "pathfinder-2e",
    "starfinder-2e": REPO / "character-sheets" / "starfinder-2e",
}
SHEET_IDS = sorted(SHEETS)


def raw_sheet(sheet_id: str) -> dict:
    return json.loads((SHEETS[sheet_id] / f"{sheet_id}.json").read_text(encoding="utf-8"))


SCHEMA = json.loads((REPO / "schema" / "character-sheet.schema.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("sheet_id", SHEET_IDS)
def test_installs_with_its_layouts(sheet_id):
    # Imported here, so the schema tests below still run without Grimoire.
    engine = pytest.importorskip("pf2e_sheet_engine")
    sheet = engine.load_sheet(sheet_id)
    assert sheet["layout_ast"], "the layout should be read in"


@pytest.mark.parametrize("sheet_id", SHEET_IDS)
def test_passes_the_repository_schema(sheet_id):
    jsonschema.validate(raw_sheet(sheet_id), SCHEMA)


@pytest.mark.parametrize("sheet_id", SHEET_IDS)
def test_actions_drawn_on_both_layouts(sheet_id):
    """Every action has a <g-action> on the desktop and the mobile layout."""
    raw = raw_sheet(sheet_id)
    folder: Path = SHEETS[sheet_id]
    for key in ("layout_file", "mobile_layout_file"):
        if key not in raw:
            continue
        html = (folder / raw[key]).read_text(encoding="utf-8")
        for action in raw.get("actions") or []:
            assert f'name="{action["name"]}"' in html, f"{raw[key]} lacks the {action['name']} button"


def test_schema_refuses_an_unknown_step_key():
    raw = raw_sheet("pathfinder-2e")
    raw["prompts"] = {
        "probe": {
            "label": "Probe",
            "steps": [{"key": "x", "type": "number", "bogus": 1}],
            "apply": [{"set": "hp_temp", "to": "answer.x"}],
        }
    }
    with pytest.raises(jsonschema.ValidationError, match="bogus"):
        jsonschema.validate(raw, SCHEMA)
