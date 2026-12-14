"""Tests for the Forged in the Dark SRD abilities converter and its pack.

The converter reads `Blades-in-the-Dark-SRD.md` from a checkout of
amazingrando/blades-in-the-dark-srd-content. These tests run it over small
markdown files shaped like that one, so they need no checkout: the section
bounds, the stray "##" heading the SRD gives Fortitude, the crew abilities that
must stay out, and every failure, each of which must stop the run before it
writes anything. The last tests read the committed pack itself.
"""
# Governing: SPEC-0008 REQ "SRD Abilities Pack", REQ "Setting Material Excluded",
# REQ "Committed, Reproducible Converter", REQ "Error Handling Standards", ADR-0004
import importlib.util
import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PACK = REPO / "content-packs" / "forged-in-the-dark-srd"
SHEET = REPO / "character-sheets" / "forged-in-the-dark" / "forged-in-the-dark.json"

_spec = importlib.util.spec_from_file_location(
    "import_srd", REPO / "scripts" / "forged-in-the-dark" / "import_srd.py"
)
import_srd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(import_srd)

SRD = """\
# Character playbook

## Special abilities

Choose seven special abilities for you playbook. Here are several examples.

### Battleborn

You may expend your **special armor** to reduce harm from an attack in combat.

> When you use this ability, tick the special armor box.
>
> Your special armor is restored at the beginning of downtime.

### Mule

Your load limits are higher. Light: 5. Normal: 7. Heavy: 8.

### Rook's gambit

Take **2 stress** to roll your best action rating while performing a *different* action.

## Fortitude

You may expend your **special armor** to resist a consequence of fatigue.

## Character items

Add a list of five distinctive items.

# Crew playbook

## Crew special abilities

### Deadly

Each PC may add +1 action rating to Hunt, Prowl, or Skirmish.
"""


@pytest.fixture(autouse=True)
def no_website_fixes(monkeypatch):
    # The real fixes name abilities the small fixtures do not have.
    monkeypatch.setattr(import_srd, "WEBSITE_FIXES", {})


def checkout(tmp_path, text=SRD):
    root = tmp_path / "srd"
    root.mkdir()
    (root / import_srd.SRD_FILE).write_text(text, encoding="utf-8")
    return root


def run(tmp_path, root):
    out = tmp_path / "pack"
    code = import_srd.main([str(root), "--out", str(out)])
    return code, out


def entries(out):
    return json.loads((out / "ability.json").read_text(encoding="utf-8"))


def test_every_heading_in_the_section_is_one_ability(tmp_path):
    code, out = run(tmp_path, checkout(tmp_path))
    assert code == 0
    assert [e["name"] for e in entries(out)] == ["Battleborn", "Mule", "Rook's gambit", "Fortitude"]


def test_a_crew_ability_is_not_written(tmp_path):
    code, out = run(tmp_path, checkout(tmp_path))
    assert "Deadly" not in {e["name"] for e in entries(out)}


def test_the_description_is_the_rule_then_its_explanation_in_plain_text(tmp_path):
    code, out = run(tmp_path, checkout(tmp_path))
    battleborn = entries(out)[0]
    assert battleborn == {
        "_id": "battleborn",
        "name": "Battleborn",
        "description": "You may expend your special armor to reduce harm from an attack in combat."
        "\n\nWhen you use this ability, tick the special armor box."
        "\n\nYour special armor is restored at the beginning of downtime.",
    }
    assert entries(out)[2]["description"].count("*") == 0


def test_ids_are_slugs_and_mule_is_mule(tmp_path):
    code, out = run(tmp_path, checkout(tmp_path))
    assert [e["_id"] for e in entries(out)] == ["battleborn", "mule", "rooks-gambit", "fortitude"]


def test_two_runs_write_the_same_bytes(tmp_path):
    root = checkout(tmp_path)
    run(tmp_path, root)
    first = (tmp_path / "pack" / "ability.json").read_bytes()
    run(tmp_path, root)
    assert (tmp_path / "pack" / "ability.json").read_bytes() == first


def test_a_website_fix_corrects_the_name_and_text(tmp_path, monkeypatch):
    monkeypatch.setattr(import_srd, "WEBSITE_FIXES", {
        "Rook's gambit": {"name": "Rook's Gambit", "text": {"best action": "best"}},
    })
    code, out = run(tmp_path, checkout(tmp_path))
    gambit = entries(out)[2]
    assert (gambit["_id"], gambit["name"]) == ("rooks-gambit", "Rook's Gambit")
    assert "roll your best rating" in gambit["description"]


def failure(tmp_path, capsys, root):
    code, out = run(tmp_path, root)
    assert code != 0
    assert not out.exists(), "a failed run must write nothing"
    err = capsys.readouterr().err.strip()
    assert err.startswith("error: ") and "\n" not in err
    return err


def test_a_checkout_without_the_srd_file_names_it(tmp_path, capsys):
    root = tmp_path / "empty"
    root.mkdir()
    assert "Blades-in-the-Dark-SRD.md" in failure(tmp_path, capsys, root)


def test_a_missing_section_heading_is_named(tmp_path, capsys):
    root = checkout(tmp_path, SRD.replace("## Special abilities", "## Abilities"))
    assert "'## Special abilities'" in failure(tmp_path, capsys, root)


def test_a_missing_end_heading_is_named(tmp_path, capsys):
    root = checkout(tmp_path, SRD.replace("## Character items", "## Items"))
    assert "'## Character items'" in failure(tmp_path, capsys, root)


def test_an_ability_with_no_rule_stops_the_run(tmp_path, capsys):
    root = checkout(tmp_path, SRD.replace(
        "Your load limits are higher. Light: 5. Normal: 7. Heavy: 8.", "> Only a note."))
    assert "ability has no description: Mule" in failure(tmp_path, capsys, root)


def test_a_setting_name_stops_the_run_naming_ability_and_term(tmp_path, capsys):
    root = checkout(tmp_path, SRD.replace("Heavy: 8.", "Heavy: 8. As carried in Doskvol."))
    err = failure(tmp_path, capsys, root)
    assert "'Doskvol'" in err and "Mule" in err


def test_a_website_fix_that_no_longer_applies_stops_the_run(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(import_srd, "WEBSITE_FIXES", {"Mule": {"text": {"Heavy: 9": "Heavy: 8"}}})
    assert "website fix no longer applies to Mule" in failure(tmp_path, capsys, checkout(tmp_path))


def test_a_website_fix_naming_no_ability_stops_the_run(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(import_srd, "WEBSITE_FIXES", {"Iron will": {"name": "Iron Will"}})
    assert "website fix names no ability: Iron will" in failure(tmp_path, capsys, checkout(tmp_path))


def test_the_denylist_is_the_specs():
    assert import_srd.SETTING_NAMES == (
        "Duskwall", "Doskvol", "Shattered Isles", "Akoros", "Skovlan",
        "Iruvia", "Severos", "Tycheros", "Dagger Isles",
    )


# The committed pack.

pack = json.loads((PACK / "ability.json").read_text(encoding="utf-8"))
meta = json.loads((PACK / "_meta.json").read_text(encoding="utf-8"))


def test_the_pack_holds_the_srd_abilities_with_mule_as_mule():
    by_id = {e["_id"]: e for e in pack}
    assert len(pack) == len(by_id) == 42
    for ability in ("battleborn", "mule", "vigorous"):
        assert by_id[ability]["description"]
    assert by_id["mule"]["description"].startswith("Your load limits are higher. Light: 5. Normal: 7. Heavy: 8.")


def test_the_pack_carries_only_what_the_sheet_declares():
    declared = set(json.loads(SHEET.read_text(encoding="utf-8"))["content_types"]["ability"]["fields"])
    assert all(set(e) - {"_id"} <= declared for e in pack)


def test_the_pack_names_no_setting_and_no_crew_ability():
    text = json.dumps(pack).lower()
    assert not any(term.lower() in text for term in import_srd.SETTING_NAMES)
    assert not {"Deadly", "Patron", "Synchronized"} & {e["name"] for e in pack}


def test_the_meta_credits_the_srd_under_its_licence():
    assert meta["schema_id"] == "forged-in-the-dark"
    assert meta["license"] == "CC-BY-3.0"
    assert meta["attribution"] == json.loads(SHEET.read_text(encoding="utf-8"))["attribution"]
    assert "Blades in the Dark" not in meta["name"]
