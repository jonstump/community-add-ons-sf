"""Tests that run the forged-in-the-dark sheet's formulas through Grimoire's engine.

Grimoire's own contract tests check that every sheet here installs. They
cannot check that this sheet's arithmetic says what the Blades in the Dark
SRD says: attribute ratings, load limits with and without Mule, the stash
tiers and the two warnings. These tests evaluate the sheet with Grimoire's
`compute_values` and `run_validators` against the scenarios in SPEC-0008.

Grimoire is not a dependency of this repository, so the module skips with a
reason when its backend cannot be imported. The `grimoire-contract` CI job
sets `GRIMOIRE_PATH` to its Grimoire checkout and `REQUIRE_GRIMOIRE=true`, so
there a missing engine fails the run instead of skipping it.
"""
# Governing: SPEC-0008 REQ "Actions and Attributes", REQ "Stress, Trauma and Vice",
# REQ "Harm, Healing and Armor", REQ "Load and Items", REQ "Coin, Stash and XP",
# REQ "Identity and Relationships", REQ "Special Abilities", ADR-0004
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SHEET = REPO / "character-sheets" / "forged-in-the-dark" / "forged-in-the-dark.json"

grimoire_path = os.environ.get("GRIMOIRE_PATH")
if grimoire_path:
    sys.path.insert(0, grimoire_path)
try:
    from backend.services.characters.schema.evaluation import (
        coerce_value,
        compute_values,
        run_validators,
    )
    from backend.services.characters.schema.validate import validate_schema
except ImportError:
    if os.environ.get("REQUIRE_GRIMOIRE", "").lower() == "true":
        raise
    pytest.skip(
        "needs Grimoire's sheet engine: set GRIMOIRE_PATH to a Grimoire"
        " checkout and have its requirements installed (the grimoire-contract"
        " job does both)",
        allow_module_level=True,
    )

document = json.loads(SHEET.read_text(encoding="utf-8"))
sheet = validate_schema(document)
fields = sheet["fields"]

ACTIONS = {
    "insight": ("hunt", "study", "survey", "tinker"),
    "prowess": ("finesse", "prowl", "skirmish", "wreck"),
    "resolve": ("attune", "command", "consort", "sway"),
}
TRAUMA = ["Cold", "Haunted", "Obsessed", "Paranoid", "Reckless", "Soft", "Unstable", "Vicious"]
VICES = ["Faith", "Gambling", "Luxury", "Obligation", "Pleasure", "Stupor", "Weird"]


def computed(data, entries=None):
    return compute_values(sheet, data, entries)


def warnings(data, entries=None):
    return [v["message"] for v in run_validators(sheet, data, entries)]


def test_the_sheet_names_no_blades_title_and_credits_the_srd():
    assert "Blades in the Dark" not in document["name"]
    assert "Blades in the Dark" not in document["system"]
    assert document["license"] == "CC-BY-3.0"
    assert document["attribution"].startswith("This work is based on Blades in the Dark")


def test_the_attribute_rating_counts_actions_with_a_dot():
    assert computed({"hunt": 2, "study": 0, "survey": 1, "tinker": 0})["insight"] == 2


@pytest.mark.parametrize("attribute", ACTIONS)
def test_each_attribute_reads_its_own_four_actions(attribute):
    assert computed({action: 4 for action in ACTIONS[attribute]})[attribute] == 4
    others = [a for name, actions in ACTIONS.items() if name != attribute for a in actions]
    assert computed({action: 3 for action in others})[attribute] == 0


def test_an_action_above_four_is_refused():
    assert coerce_value(fields["skirmish"], 5) == 4


def test_stress_is_nine_and_the_option_lists_match_the_srd():
    assert (fields["stress"]["min"], fields["stress"]["max"]) == (0, 9)
    assert fields["trauma"]["options"] == TRAUMA
    assert fields["vice"]["options"] == VICES


def test_a_fourth_trauma_warns_without_blocking():
    assert warnings({"trauma": TRAUMA[:3]}) == []
    assert warnings({"trauma": TRAUMA[:4]}) == ["Four trauma conditions: the character must retire."]


def test_harm_boxes_are_one_two_two_with_their_penalties():
    harm = [(name, f["label"]) for name, f in fields.items() if name.startswith("harm_")]
    assert harm == [
        ("harm_3", "Harm 3 (Need Help)"),
        ("harm_2a", "Harm 2 (-1D)"),
        ("harm_2b", "Harm 2 (-1D)"),
        ("harm_1a", "Harm 1 (Reduced Effect)"),
        ("harm_1b", "Harm 1 (Reduced Effect)"),
    ]
    assert (fields["healing"]["min"], fields["healing"]["max"]) == (0, 4)
    assert all(fields[k]["type"] == "checkbox" for k in ("armor", "armor_heavy", "armor_special"))


@pytest.mark.parametrize("load,limit", [("Light", 3), ("Normal", 5), ("Heavy", 6)])
def test_the_load_limit_follows_the_planned_load(load, limit):
    assert computed({"load": load})["load_limit"] == limit


def test_over_planned_load_warns_and_counts_only_carried_items():
    items = [
        {"name": "Blade", "load": 2, "carried": True},
        {"name": "Pistol", "load": 3, "carried": True},
        {"name": "Lantern", "load": 1, "carried": True},
        {"name": "Tools", "load": 2, "carried": False},
    ]
    data = {"load": "Normal", "items": items}
    assert computed(data)["load_carried"] == 6
    assert warnings(data) == ["The load carried is more than the load limit."]


@pytest.mark.parametrize("load,limit", [("Light", 5), ("Normal", 7), ("Heavy", 8)])
def test_mule_from_the_pack_raises_the_load_limit(load, limit):
    data = {"load": load, "abilities": [{"_ref": "mule", "_source": "forged-in-the-dark-srd"}]}
    entries = {"mule": {"name": "Mule", "description": "Your load limits are higher."}}
    assert computed(data, entries)["load_limit"] == limit


def test_mule_typed_in_as_a_custom_ability_counts_too():
    data = {"load": "Normal", "abilities": [{"_inline": True, "name": "Mule", "description": ""}]}
    assert computed(data)["load_limit"] == 7


@pytest.mark.parametrize(
    "stash,tier",
    [(0, "Poor soul"), (10, "Poor soul"), (11, "Meager"), (20, "Meager"),
     (21, "Modest"), (25, "Modest"), (39, "Modest"), (40, "Fine")],
)
def test_the_stash_tier_follows_the_srd_bands(stash, tier):
    assert computed({"stash": stash})["stash_tier"] == tier


def test_the_tracks_have_the_srd_lengths():
    bounds = {k: (fields[k]["min"], fields[k]["max"]) for k in
              ("coin", "stash", "insight_xp", "prowess_xp", "resolve_xp", "playbook_xp")}
    assert bounds == {"coin": (0, 4), "stash": (0, 40), "insight_xp": (0, 6),
                      "prowess_xp": (0, 6), "resolve_xp": (0, 6), "playbook_xp": (0, 8)}


def test_the_playbook_is_free_text_and_nothing_reads_it():
    assert fields["playbook"]["type"] == "text"
    assert fields["heritage"]["type"] == "text"
    formulas = [c["formula"] for c in document["computed"].values()]
    formulas += [v["rule"] for v in document["validators"]]
    assert not any("playbook" in f or "heritage" in f for f in formulas)


def test_abilities_take_custom_entries_and_a_new_sheet_starts_clean():
    assert fields["abilities"]["type"] == "content_list"
    assert fields["abilities"]["allow_freeform"] is True
    assert set(document["content_types"]["ability"]["fields"]) == {"name", "description"}
    assert warnings({}) == []
    assert computed({})["load_limit"] == 5
