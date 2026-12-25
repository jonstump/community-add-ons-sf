"""The pathfinder-2e and starfinder-2e rules checker, run through Grimoire's engine.

Each validator is evaluated against a legal fixture character and against one
that breaks its rule. The fixtures carry the pack properties SPEC-0016 adds
(`boost_list`, `key_options`, `progression`, `prereq_*`, `tradition_list`,
`kind`, item properties), written by hand here so the checker is tested apart
from the converter.
"""
# Governing: SPEC-0016 REQ "Install-Time Validation", REQ "Checker Ability-Boost Accounting", REQ "Checker Feat Gating and Prerequisites", REQ "Checker Spell Gating and Tradition", REQ "Checker Proficiencies Match the Class", REQ "Checker Bulk and Investment", REQ "Checker Key Ability", REQ "Existing Validators Kept", REQ "One Build, Two Systems", ADR-0009
import copy
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SHEET_IDS = ["pathfinder-2e", "starfinder-2e"]


def test_sheets_match_the_generator():
    """The committed sheets are what build_pf2e_sf2e_checker.py writes."""
    result = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "build_pf2e_sf2e_checker.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


engine = pytest.importorskip("pf2e_sheet_engine")


def progression(**flags):
    """20 progression rows; each flag names the levels it is true at."""
    rows = []
    for level in range(1, 21):
        row = {"level": level, "max_rank": flags.get("max_rank", lambda _: 0)(level)}
        for key in ("class_feat", "skill_feat", "general_feat", "ancestry_feat", "skill_increase"):
            row[key] = level in flags.get(key, ())
        row["ability_boosts"] = level in (5, 10, 15, 20)
        rows.append(row)
    return rows


FEAT_LEVELS = dict(
    class_feat=(1, *range(2, 21, 2)),
    skill_feat=tuple(range(2, 21, 2)),
    general_feat=(3, 7, 11, 15, 19),
    ancestry_feat=(1, 5, 9, 13, 17),
    skill_increase=tuple(range(3, 21, 2)),
)

ENTRIES = {
    "dwarf": {
        "name": "Dwarf", "hp": 10, "boost_list": ["constitution", "wisdom"],
        "free_boosts": 1, "flaw_list": ["charisma"],
    },
    "acolyte": {
        "name": "Acolyte", "boost_choices": ["intelligence", "wisdom"],
        "free_boosts": 1, "skills": ["Religion"],
    },
    "fighter": {
        "name": "Fighter", "key_options": ["strength", "dexterity"], "trained_skills": [],
        "light_armor": 2, "medium_armor": 2, "heavy_armor": 2,
        "simple_weapons": 4, "martial_weapons": 4, "advanced_weapons": 2,
        "tradition": "", "progression": progression(**FEAT_LEVELS),
    },
    "wizard": {
        "name": "Wizard", "key_options": ["intelligence"], "trained_skills": ["Arcana"],
        "light_armor": 0, "medium_armor": 0, "heavy_armor": 0,
        "simple_weapons": 2, "martial_weapons": 0, "advanced_weapons": 0,
        "tradition": "Arcane", "caster": "full",
        "progression": progression(max_rank=lambda level: min(10, -(-level // 2)), **FEAT_LEVELS),
    },
    "cleric": {
        "name": "Cleric", "key_options": ["wisdom"], "trained_skills": ["Religion"],
        "light_armor": 2, "medium_armor": 2, "heavy_armor": 0,
        "simple_weapons": 2, "martial_weapons": 0, "advanced_weapons": 0,
        "tradition": "Divine", "caster": "full",
        "progression": progression(max_rank=lambda level: min(10, -(-level // 2)), **FEAT_LEVELS),
    },
    "soldier": {
        "name": "Soldier", "key_options": ["constitution"], "trained_skills": ["Piloting"],
        "light_armor": 2, "medium_armor": 2, "heavy_armor": 2,
        "simple_weapons": 2, "martial_weapons": 2, "advanced_weapons": 0,
        "tradition": "", "progression": progression(**FEAT_LEVELS),
    },
    "power-attack": {"name": "Power Attack", "level": 1, "category": "Class", "prereq_level": 1},
    "sudden-charge": {"name": "Sudden Charge", "level": 1, "category": "Class"},
    "big-feat": {"name": "Big Feat", "level": 4, "category": "Class", "prereq_level": 4},
    "strong-feat": {
        "name": "Strong Feat", "level": 1, "category": "General",
        "prereq_abilities": [{"ability": "strength", "min": 2}],
    },
    "titan-feat": {
        "name": "Titan Feat", "level": 1, "category": "General",
        "prereq_abilities": [{"ability": "strength", "min": 5}],
    },
    "athletic-feat": {
        "name": "Athletic Feat", "level": 1, "category": "Skill",
        "prereq_skills": [{"skill": "Athletics", "rank": 2}],
    },
    "quick-feat": {"name": "Quick Feat", "level": 1, "category": "Skill"},
    "adapted-cantrip": {"name": "Adapted Cantrip", "level": 1, "category": "Ancestry"},
    "adaptive-adept": {
        "name": "Adaptive Adept", "level": 5, "category": "Ancestry",
        "prereq_feats": [{"id": "adapted-cantrip"}],
    },
    "fireball": {"name": "Fireball", "rank": 3, "kind": "spell", "tradition_list": ["Arcane", "Primal"]},
    "force-barrage": {"name": "Force Barrage", "rank": 1, "kind": "spell", "tradition_list": ["Arcane", "Occult"]},
    "heal": {"name": "Heal", "rank": 1, "kind": "spell", "tradition_list": ["Divine", "Primal"]},
    "lay-on-hands": {"name": "Lay on Hands", "rank": 1, "kind": "focus", "traits": "Focus, Healing"},
    "full-plate": {
        "name": "Full Plate", "bulk_value": 4, "armor_category": "heavy", "ac_bonus": 6, "dex_cap": 0,
    },
    "longsword": {"name": "Longsword", "bulk_value": 1, "weapon_category": "martial"},
    "dagger": {"name": "Dagger", "bulk_value": 0.1, "weapon_category": "simple"},
    "ring": {"name": "Ring", "bulk_value": 0, "invested_trait": True},
}


def ref(entry_id, **per):
    found = {"_ref": entry_id}
    if per:
        found["_per"] = per
    return found


def fighter(**changes):
    """A legal 1st-level dwarf acolyte fighter: boosts add up to 9."""
    data = {
        "level": 1,
        "ancestry": ref("dwarf"),
        "background": ref("acolyte"),
        "klass": ref("fighter"),
        "ancestry_boost_mode": "standard",
        "strength": 4, "dexterity": 1, "constitution": 2,
        "intelligence": 1, "wisdom": 2, "charisma": -1,
        "key_ability": "strength",
        "armor_category": "unarmored",
        "skills_trained": ["Religion", "Athletics", "Acrobatics"],
        "skills_expert": [], "skills_master": [], "skills_legendary": [],
        "feats": [ref("power-attack"), ref("adapted-cantrip")],
        "spells": [],
        "equipment": [],
        "gear": [],
    }
    data.update(changes)
    return data


def wizard(**changes):
    data = fighter(
        klass=ref("wizard"), key_ability="intelligence",
        strength=0, intelligence=4, dexterity=2,
        skills_trained=["Religion", "Arcana"],
        feats=[], is_caster=True, spell_tradition="Arcane", caster_level=1,
    )
    data.update(changes)
    return data


@pytest.fixture(scope="module", params=SHEET_IDS)
def sheet(request):
    return engine.load_sheet(request.param)


def fired(sheet, data):
    return engine.warnings(sheet, data, copy.deepcopy(ENTRIES))


def assert_clean(sheet, data, message):
    assert message not in fired(sheet, data)


def assert_fires(sheet, data, message):
    assert message in fired(sheet, data)


# --- the empty sheet and the legal fixtures --------------------------------

def test_empty_sheet_at_level_0_is_clean(sheet):
    assert fired(sheet, {"level": 0}) == []


def test_empty_sheet_at_level_1_is_clean(sheet):
    assert fired(sheet, {"level": 1}) == []


def test_legal_fighter_is_clean(sheet):
    assert fired(sheet, fighter()) == []


def test_legal_wizard_is_clean(sheet):
    assert fired(sheet, wizard(spells=[ref("force-barrage")])) == []


# --- ability boosts --------------------------------------------------------

BOOST_TOTAL = (
    "Your attribute modifiers don't add up to what your ancestry, background, class"
    " and free boosts give (see Attribute Total and Boosts Expected)."
)


def test_boost_total_matches(sheet):
    values = engine.computed(sheet, fighter(), copy.deepcopy(ENTRIES))
    assert values["ability_total"] == 9
    assert values["ability_total_expected"] == 9


def test_one_boost_too_many(sheet):
    assert_fires(sheet, fighter(dexterity=2), BOOST_TOTAL)


def test_free_ancestry_mode_counts_two(sheet):
    data = fighter(ancestry_boost_mode="free", charisma=0, wisdom=1)
    assert_clean(sheet, data, BOOST_TOTAL)
    values = engine.computed(sheet, data, copy.deepcopy(ENTRIES))
    assert values["ability_total_expected"] == 9


def test_ancestry_boost_placed(sheet):
    message = "An attribute your ancestry boosts is below +1."
    assert_clean(sheet, fighter(), message)
    assert_fires(sheet, fighter(wisdom=0, intelligence=3), message)


def test_key_ability_at_least_plus_one(sheet):
    message = "Your key attribute is below +1."
    assert_clean(sheet, fighter(), message)
    assert_fires(sheet, fighter(strength=0, intelligence=5), message)


def test_flaw_not_placed(sheet):
    message = "An attribute your ancestry gives a flaw is above +3 at 1st level."
    assert_clean(sheet, fighter(), message)
    assert_fires(sheet, fighter(charisma=4, strength=-1), message)


# --- feats -----------------------------------------------------------------

def test_feat_above_level(sheet):
    message = "A feat is above your level."
    assert_clean(sheet, fighter(level=4, feats=[ref("big-feat")]), message)
    assert_fires(sheet, fighter(level=2, feats=[ref("big-feat")]), message)


def test_prerequisite_level(sheet):
    message = "A feat's prerequisite level is above your level."
    assert_clean(sheet, fighter(level=4, feats=[ref("big-feat")]), message)
    assert_fires(sheet, fighter(level=3, feats=[ref("big-feat")]), message)


def test_attribute_prerequisite(sheet):
    message = "A feat needs a higher attribute modifier than you have."
    assert_clean(sheet, fighter(feats=[ref("strong-feat")]), message)
    assert_fires(sheet, fighter(strength=1, feats=[ref("strong-feat")]), message)
    assert_fires(sheet, fighter(feats=[ref("titan-feat")]), message)


def test_skill_prerequisite(sheet):
    message = "A feat needs a higher skill rank than you have."
    assert_clean(sheet, fighter(skills_expert=["Athletics"], feats=[ref("athletic-feat")]), message)
    assert_fires(sheet, fighter(feats=[ref("athletic-feat")]), message)


def test_feat_prerequisite(sheet):
    message = "A feat needs another feat you don't have."
    assert_clean(
        sheet, fighter(level=5, feats=[ref("adapted-cantrip"), ref("adaptive-adept")]), message
    )
    assert_fires(sheet, fighter(level=5, feats=[ref("adaptive-adept")]), message)


def test_freeform_feat_has_no_prerequisites(sheet):
    freeform = {"_inline": True, "name": "Homebrew", "level": 1}
    assert fired(sheet, fighter(feats=[ref("power-attack"), freeform])) == []


def test_class_feat_count(sheet):
    message = "You have more class feats than your level allows."
    assert_clean(sheet, fighter(), message)
    assert_fires(sheet, fighter(feats=[ref("power-attack"), ref("sudden-charge")]), message)


def test_skill_feat_count_allows_the_background_feat(sheet):
    message = "You have more skill feats than your level and background allow."
    assert_clean(sheet, fighter(feats=[ref("quick-feat")]), message)
    assert_fires(sheet, fighter(feats=[ref("quick-feat"), ref("athletic-feat")]), message)


def test_ancestry_feat_count(sheet):
    message = "You have more ancestry feats than your level allows."
    assert_clean(sheet, fighter(), message)
    two = [ref("adapted-cantrip"), ref("adaptive-adept")]
    assert_clean(sheet, fighter(level=5, feats=two), message)
    assert_fires(sheet, fighter(level=4, feats=two), message)


def test_general_feat_count(sheet):
    message = "You have more general feats than your level allows."
    assert_clean(sheet, fighter(level=3, feats=[ref("strong-feat")]), message)
    assert_fires(sheet, fighter(level=2, feats=[ref("strong-feat")]), message)


# --- spells ----------------------------------------------------------------

def test_max_spell_rank_follows_the_progression(sheet):
    values = engine.computed(sheet, wizard(level=3), copy.deepcopy(ENTRIES))
    assert values["max_spell_rank"] == 2
    assert engine.computed(sheet, fighter(), copy.deepcopy(ENTRIES))["max_spell_rank"] == 0


def test_spell_rank(sheet):
    message = "A spell is above the highest rank you can cast."
    assert_clean(sheet, wizard(level=5, spells=[ref("fireball")]), message)
    assert_fires(sheet, wizard(level=3, spells=[ref("fireball")]), message)


def test_focus_spell_is_exempt(sheet):
    data = fighter(spells=[ref("lay-on-hands")])
    assert_clean(sheet, data, "A spell is above the highest rank you can cast.")


def test_off_tradition_spell(sheet):
    message = "A spell is not on your tradition's list."
    cleric = wizard(
        klass=ref("cleric"), key_ability="wisdom", spell_tradition="Divine",
        skills_trained=["Religion"],
    )
    assert_clean(sheet, {**cleric, "spells": [ref("heal")]}, message)
    assert_fires(sheet, {**cleric, "spells": [ref("force-barrage")]}, message)
    assert_clean(sheet, {**cleric, "spells": [ref("lay-on-hands")]}, message)


def test_class_tradition(sheet):
    message = "Your spell tradition is not your class's tradition."
    assert_clean(sheet, wizard(), message)
    assert_fires(sheet, wizard(spell_tradition="Divine"), message)


# --- proficiencies ---------------------------------------------------------

def test_wizard_in_heavy_armor(sheet):
    message = "You are not trained in heavy armor."
    assert_clean(sheet, fighter(armor_category="heavy"), message)
    assert_fires(sheet, wizard(armor_category="heavy"), message)
    assert_fires(sheet, wizard(gear=[ref("full-plate", equipped=True)]), message)
    assert_clean(sheet, wizard(gear=[ref("full-plate")]), message)


def test_untrained_weapon(sheet):
    message = "You are not trained in martial weapons."
    assert_clean(sheet, fighter(gear=[ref("longsword", equipped=True)]), message)
    assert_fires(sheet, wizard(gear=[ref("longsword", equipped=True)]), message)
    assert_clean(sheet, wizard(gear=[ref("dagger", equipped=True)]), message)


TRAINED = "A skill your class or background trains is missing from your trained skills."


def test_background_skill_dropped(sheet):
    assert_clean(sheet, fighter(), TRAINED)
    assert_fires(sheet, fighter(skills_trained=["Athletics", "Acrobatics"]), TRAINED)
    assert_clean(sheet, fighter(skills_trained=["Athletics"], skills_expert=["Religion"]), TRAINED)


def test_class_skill_dropped(sheet):
    assert_fires(sheet, wizard(skills_trained=["Religion"]), TRAINED)


def test_master_and_legendary_levels(sheet):
    assert_fires(sheet, fighter(level=6, skills_master=["Athletics"]),
                 "You can't be a master in a skill before 7th level.")
    assert_clean(sheet, fighter(level=7, skills_master=["Athletics"]),
                 "You can't be a master in a skill before 7th level.")
    assert_fires(sheet, fighter(level=14, skills_legendary=["Athletics"]),
                 "You can't be legendary in a skill before 15th level.")


# --- bulk and investment ---------------------------------------------------

def test_bulk_over_the_maximum(sheet):
    over = fighter(strength=1, dexterity=4, equipment=[{"name": "Rocks", "qty": 12, "bulk": 1}])
    found = engine.run_validators(sheet, over, copy.deepcopy(ENTRIES))
    errors = [v["message"] for v in found if v.get("severity") == "error"]
    assert errors == ["You carry more than your maximum Bulk."]


def test_encumbered(sheet):
    message = "You are encumbered: your Bulk is over your limit."
    assert_clean(sheet, fighter(equipment=[{"name": "Pack", "qty": 1, "bulk": 9}]), message)
    assert_fires(sheet, fighter(equipment=[{"name": "Pack", "qty": 1, "bulk": 10}]), message)


def test_gear_bulk_counts_quantity(sheet):
    data = fighter(gear=[ref("full-plate"), ref("dagger", qty=10)])
    assert engine.computed(sheet, data, copy.deepcopy(ENTRIES))["bulk_carried"] == 5


def test_eleven_invested_items(sheet):
    message = "You can invest no more than 10 items."
    ten = [ref("ring", invested=True)] * 10
    assert_clean(sheet, fighter(gear=ten), message)
    assert_fires(sheet, fighter(gear=ten, equipment=[{"name": "Amulet", "invested": True}]), message)


# --- key ability -----------------------------------------------------------

def test_fighter_with_intelligence_key(sheet):
    message = "Your key attribute is not one your class allows."
    assert_clean(sheet, fighter(), message)
    assert_fires(sheet, fighter(key_ability="intelligence"), message)


# --- SF2E skills -----------------------------------------------------------

def test_soldier_piloting():
    sf = engine.load_sheet("starfinder-2e")
    soldier = fighter(klass=ref("soldier"), key_ability="constitution", strength=3, constitution=3)
    assert TRAINED not in fired(sf, {**soldier, "skills_trained": ["Religion", "Piloting"]})
    assert TRAINED in fired(sf, soldier)


def test_ancestry_alone_is_clean(sheet):
    """A versatile heritage on a dwarf, nothing else set: the boosts are not placed yet."""
    data = {"level": 1, "ancestry": ref("dwarf"), "heritage": {"_ref": "aiuvarin"}}
    assert fired(sheet, data) == []
