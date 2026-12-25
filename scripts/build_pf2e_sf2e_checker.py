#!/usr/bin/env python3
"""Write the rules checker and creator into the pathfinder-2e and starfinder-2e sheets.

The checker is the same for both systems except for the skill list, so it is
built here once and written into each sheet, rather than copied by hand: the
skill formulas list every skill by name, and a hand copy would drift.

What this script owns in each sheet's JSON:

- the creation-data properties the packs carry, in `content_types` (ancestry,
  background, class, feat, spell, and a sheet-level `item`);
- the `gear` list, the `<ability>_partial` checkboxes and `ancestry_boost_mode`;
- `key_ability`'s `default_from`;
- the checker's computed values, and every validator after the two the sheets
  already had;
- `level` (0 means not yet created) and how the derived numbers read it,
  `grimoire_min_version`, `start_prompt`,
  the `create`, `level_up` and `treat_wounds` prompts, and the table actions.

It is idempotent: running it again writes the same files. The sheets' version
is not changed here; bump it in the same change.

    python3 scripts/build_pf2e_sf2e_checker.py          # write both sheets
    python3 scripts/build_pf2e_sf2e_checker.py --check  # fail if out of date
"""
# Governing: ADR-0009 (creator and rules checker), SPEC-0016 REQ "One Build, Two Systems", REQ "Declared, Versioned and Indexed Together", REQ "Creation Start Prompt", REQ "Level-Up Prompt", REQ "Rest and Table Actions"
import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

ABILITIES = ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]

PF2E_SKILLS = [
    "Acrobatics", "Arcana", "Athletics", "Crafting", "Deception", "Diplomacy",
    "Intimidation", "Medicine", "Nature", "Occultism", "Performance", "Religion",
    "Society", "Stealth", "Survival", "Thievery",
]
SF2E_SKILLS = sorted(PF2E_SKILLS + ["Computers", "Piloting"])

SYSTEMS = {
    "pathfinder-2e": {"skills": PF2E_SKILLS, "grade": False},
    "starfinder-2e": {"skills": SF2E_SKILLS, "grade": True},
}

# The two validators the sheets had before the checker. They stay first, with
# their messages unchanged (SPEC-0016 REQ "Existing Validators Kept").
KEPT_VALIDATORS = 2

PROF_OPTIONS = [
    {"value": 0, "label": "Untrained"},
    {"value": 2, "label": "Trained"},
    {"value": 4, "label": "Expert"},
    {"value": 6, "label": "Master"},
    {"value": 8, "label": "Legendary"},
]
ABILITY_OPTIONS = [{"value": a, "label": a.capitalize()} for a in ABILITIES]


# --- formula helpers -------------------------------------------------------

def ability_of(name_expr: str) -> str:
    """The modifier of the ability a formula names: `strength` for 'strength'."""
    out = ABILITIES[-1]
    for ability in reversed(ABILITIES[:-1]):
        out = f"({name_expr} == '{ability}' ? {ability} : {out})"
    return out


def skill_rank(skill_expr: str) -> str:
    """A skill's rank: trained 1, expert 2, master 3, legendary 4, else 0."""
    return (
        f"(contains(skills_legendary, {skill_expr}) ? 4 : "
        f"(contains(skills_master, {skill_expr}) ? 3 : "
        f"(contains(skills_expert, {skill_expr}) ? 2 : "
        f"(contains(skills_trained, {skill_expr}) ? 1 : 0))))"
    )


def any_of(parts: list[str]) -> str:
    return "(" + " or ".join(parts) + ")"


# --- content types ---------------------------------------------------------

def list_property(label: str, columns: list[dict]) -> dict:
    return {"type": "list", "label": label, "columns": columns}


def creation_properties(system: dict) -> dict:
    """The new properties per content type, as SPEC-0016's enrichment lists them."""
    item = {
        "name": {"type": "text", "label": "Name"},
        "level": {"type": "number", "label": "Level"},
        "price": {"type": "text", "label": "Price"},
        "bulk": {"type": "text", "label": "Bulk"},
        "traits": {"type": "text", "label": "Traits"},
        "rarity": {"type": "text", "label": "Rarity"},
        "usage": {"type": "text", "label": "Usage"},
        "category": {"type": "text", "label": "Type"},
        "description": {"type": "textarea", "label": "Description"},
        "bulk_value": {"type": "number", "label": "Bulk (number)"},
        "item_type": {"type": "text", "label": "Item Type"},
        "ac_bonus": {"type": "number", "label": "AC Bonus"},
        "dex_cap": {"type": "number", "label": "Dex Cap"},
        "check_penalty": {"type": "number", "label": "Check Penalty"},
        "speed_penalty": {"type": "number", "label": "Speed Penalty"},
        "strength_req": {"type": "number", "label": "Strength"},
        "armor_category": {"type": "text", "label": "Armor Category"},
        "armor_group": {"type": "text", "label": "Armor Group"},
        "weapon_category": {"type": "text", "label": "Weapon Category"},
        "weapon_group": {"type": "text", "label": "Weapon Group"},
        "damage": {"type": "text", "label": "Damage"},
        "weapon_traits": {"type": "text", "label": "Weapon Traits"},
        "invested_trait": {"type": "checkbox", "label": "Invested"},
    }
    if system["grade"]:
        item["grade"] = {"type": "text", "label": "Grade"}
    abilities = {"type": "multiselect", "options": ABILITY_OPTIONS}
    return {
        "ancestry": {
            "boost_list": {**abilities, "label": "Fixed Boosts"},
            "free_boosts": {"type": "number", "label": "Free Boosts"},
            "flaw_list": {**abilities, "label": "Flaws"},
        },
        "background": {
            "boost_choices": {**abilities, "label": "Boost Choices"},
            "free_boosts": {"type": "number", "label": "Free Boosts"},
        },
        "class": {
            "key_options": {**abilities, "label": "Key Attribute Options"},
            "simple_weapons": {"type": "select", "label": "Simple Weapons", "options": PROF_OPTIONS},
            "martial_weapons": {"type": "select", "label": "Martial Weapons", "options": PROF_OPTIONS},
            "advanced_weapons": {"type": "select", "label": "Advanced Weapons", "options": PROF_OPTIONS},
            "unarmed_attacks": {"type": "select", "label": "Unarmed Attacks", "options": PROF_OPTIONS},
            "caster": {"type": "select", "label": "Caster", "options": ["full", "bounded", "none"]},
            "progression": list_property("Progression", [
                {"key": "level", "type": "number", "label": "Level"},
                {"key": "feature_ids", "type": "text", "label": "Feature Ids"},
                {"key": "feature_names", "type": "text", "label": "Features"},
                {"key": "class_feat", "type": "checkbox", "label": "Class Feat"},
                {"key": "skill_feat", "type": "checkbox", "label": "Skill Feat"},
                {"key": "general_feat", "type": "checkbox", "label": "General Feat"},
                {"key": "ancestry_feat", "type": "checkbox", "label": "Ancestry Feat"},
                {"key": "skill_increase", "type": "checkbox", "label": "Skill Increase"},
                {"key": "ability_boosts", "type": "checkbox", "label": "Boosts"},
                {"key": "max_rank", "type": "number", "label": "Max Rank"},
            ]),
        },
        "feat": {
            "prereq_level": {"type": "number", "label": "Prerequisite Level"},
            "prereq_abilities": list_property("Prerequisite Attributes", [
                {"key": "ability", "type": "text", "label": "Attribute"},
                {"key": "min", "type": "number", "label": "Minimum"},
            ]),
            "prereq_skills": list_property("Prerequisite Skills", [
                {"key": "skill", "type": "text", "label": "Skill"},
                {"key": "rank", "type": "number", "label": "Rank"},
            ]),
            "prereq_feats": list_property("Prerequisite Feats", [
                {"key": "id", "type": "text", "label": "Feat Id"},
            ]),
        },
        "spell": {
            "tradition_list": {
                "type": "multiselect", "label": "Tradition List",
                "options": ["Arcane", "Divine", "Occult", "Primal"],
            },
            "kind": {"type": "select", "label": "Kind", "options": ["cantrip", "spell", "focus"]},
        },
        "item": item,
    }


ITEM_TYPE = {
    "label": "Item",
    "label_plural": "Items",
    "identity_field": "name",
    "sort_default": ["level", "name"],
    "search_fields": ["name", "traits", "description"],
    "filter_fields": ["category", "level", "rarity", "usage"],
    "compact_display": "{category} {level} \u00b7 {traits}",
}


# --- fields ----------------------------------------------------------------

def new_fields() -> dict:
    fields = {
        "ancestry_boost_mode": {
            "type": "select",
            "label": "Ancestry Boosts",
            "default": "standard",
            "options": [
                {"value": "standard", "label": "Standard"},
                {"value": "free", "label": "Two free boosts"},
            ],
        },
    }
    for ability in ABILITIES:
        fields[f"{ability}_partial"] = {
            "type": "checkbox",
            "label": f"{ability.capitalize()} partial boost",
        }
    fields["gear"] = {
        "type": "content_list",
        "label": "Gear",
        "content_type": "item",
        "allow_freeform": True,
        "per_entry_fields": {
            "qty": {"type": "number", "label": "Qty", "default": 1, "min": 0},
            "equipped": {"type": "checkbox", "label": "Worn"},
            "invested": {"type": "checkbox", "label": "Inv."},
        },
        "display_columns": ["category", "level", "bulk"],
    }
    return fields


KEY_ABILITY_TEXT = (
    "(contains(ref(klass, 'key_ability'), 'Strength') ? 'strength' : "
    "(contains(ref(klass, 'key_ability'), 'Dexterity') ? 'dexterity' : "
    "(contains(ref(klass, 'key_ability'), 'Constitution') ? 'constitution' : "
    "(contains(ref(klass, 'key_ability'), 'Intelligence') ? 'intelligence' : "
    "(contains(ref(klass, 'key_ability'), 'Wisdom') ? 'wisdom' : "
    "(contains(ref(klass, 'key_ability'), 'Charisma') ? 'charisma' : ''))))))"
)
# The class's first key_options entry; the key_ability text where a pack has
# not been rebuilt with key_options yet.
KEY_ABILITY_DEFAULT = (
    f"len(ref(klass, 'key_options')) > 0 ? at(ref(klass, 'key_options'), 0) : {KEY_ABILITY_TEXT}"
)


# --- computed values -------------------------------------------------------

def computed_values() -> dict:
    progression = "ref(klass, 'progression')"
    return {
        "ability_total": {
            "formula": " + ".join(ABILITIES),
            "label": "Attribute Total",
        },
        "ability_total_expected": {
            "formula": (
                "(ancestry_boost_mode == 'free' ? 2 : len(ref(ancestry, 'boost_list'))"
                " + ref(ancestry, 'free_boosts') - len(ref(ancestry, 'flaw_list')))"
                " + (ref(background, 'name') == '' ? 0 : 1 + ref(background, 'free_boosts'))"
                " + (ref(klass, 'name') == '' ? 0 : 1)"
                " + 4"
                " + 4 * ((level >= 5 ? 1 : 0) + (level >= 10 ? 1 : 0)"
                " + (level >= 15 ? 1 : 0) + (level >= 20 ? 1 : 0))"
                " - (" + " + ".join(f"({a}_partial ? 1 : 0)" for a in ABILITIES) + ")"
            ),
            "label": "Boosts Expected",
        },
        "max_spell_rank": {
            "formula": (
                f"len({progression}) > 0"
                f" ? max_each({progression}, row.max_rank, row.level <= level, 0)"
                " : (caster_level > 0 ? min(10, ceil(level / 2)) : 0)"
            ),
            "label": "Highest Spell Rank",
        },
        "bulk_carried": {
            "formula": "floor(sum_qty(equipment, 'bulk') + sum_qty(gear, 'bulk_value'))",
            "label": "Bulk",
        },
        "bulk_limit": {"formula": "5 + strength", "label": "Bulk Limit"},
        "bulk_max": {"formula": "10 + strength", "label": "Bulk Maximum"},
        "invested_count": {
            "formula": "count_where(equipment, 'invested') + count_refs(gear, 'invested')",
            "label": "Invested",
        },
    }


# --- validators ------------------------------------------------------------

def feat_count_rule(category: str, flag: str, extra: int) -> str:
    allowed = f"count_each(ref(klass, 'progression'), row.{flag} and row.level <= level)"
    if extra:
        allowed = f"{allowed} + {extra}"
    return (
        "len(ref(klass, 'progression')) == 0"
        f" or count_refs(feats, 'category', '{category}') <= {allowed}"
    )


def validators(system: dict) -> list[dict]:
    skills = system["skills"]
    out = []

    def add(rule: str, message: str, severity: str = "warning") -> None:
        entry = {"rule": rule, "message": message}
        if severity != "warning":
            entry["severity"] = severity
        out.append(entry)

    # Ability-boost accounting (SPEC-0016 REQ "Checker Ability-Boost Accounting").
    add(
        "level < 1 or level > 4 or ref(ancestry, 'name') == '' or ref(background, 'name') == ''"
        " or ability_total == ability_total_expected",
        "Your attribute modifiers don't add up to what your ancestry, background, class"
        " and free boosts give (see Attribute Total and Boosts Expected).",
    )
    add(
        "ref(background, 'name') == '' or ancestry_boost_mode == 'free' or level != 1 or not "
        + any_of([f"(contains(ref(ancestry, 'boost_list'), '{a}') and {a} < 1)" for a in ABILITIES]),
        "An attribute your ancestry boosts is below +1.",
    )
    add(
        "ref(klass, 'name') == '' or key_ability == '' or " + ability_of("key_ability") + " >= 1",
        "Your key attribute is below +1.",
    )
    add(
        "ref(background, 'name') == '' or ancestry_boost_mode == 'free' or level != 1 or not "
        + any_of([f"(contains(ref(ancestry, 'flaw_list'), '{a}') and {a} > 3)" for a in ABILITIES]),
        "An attribute your ancestry gives a flaw is above +3 at 1st level.",
    )

    # Feat gating and prerequisites (REQ "Checker Feat Gating and Prerequisites").
    add("count_each(feats, row.level > level) == 0", "A feat is above your level.")
    add(
        "count_each(feats, row.prereq_level > level) == 0",
        "A feat's prerequisite level is above your level.",
    )
    add(
        "count_each(feats, count_each(row.prereq_abilities, "
        + ability_of("row.ability") + " < row.min) > 0) == 0",
        "A feat needs a higher attribute modifier than you have.",
    )
    add(
        "count_each(feats, count_each(row.prereq_skills, "
        + skill_rank("row.skill") + " < row.rank) > 0) == 0",
        "A feat needs a higher skill rank than you have.",
    )
    add(
        "count_each(feats, count_each(row.prereq_feats, not has_ref(feats, row.id)) > 0) == 0",
        "A feat needs another feat you don't have.",
    )
    add(feat_count_rule("class", "class_feat", 0), "You have more class feats than your level allows.")
    add(
        feat_count_rule("ancestry", "ancestry_feat", 0),
        "You have more ancestry feats than your level allows.",
    )
    add(
        feat_count_rule("skill", "skill_feat", 1),
        "You have more skill feats than your level and background allow.",
    )
    add(
        feat_count_rule("general", "general_feat", 0),
        "You have more general feats than your level allows.",
    )

    # Spells (REQ "Checker Spell Gating and Tradition").
    add(
        "count_each(spells, row.kind != 'focus' and not contains(row.traits, 'Focus')"
        " and row.rank > max_spell_rank) == 0",
        "A spell is above the highest rank you can cast.",
    )
    add(
        "not is_caster or spell_tradition == '' or count_each(spells, row.kind != 'focus'"
        " and len(row.tradition_list) > 0 and not contains(row.tradition_list, spell_tradition)) == 0",
        "A spell is not on your tradition's list.",
    )
    add(
        "ref(klass, 'tradition') == '' or spell_tradition == ''"
        " or spell_tradition == ref(klass, 'tradition')",
        "Your spell tradition is not your class's tradition.",
    )

    # Proficiencies (REQ "Checker Proficiencies Match the Class").
    for category in ("light", "medium", "heavy"):
        worn = (
            f"(armor_category == '{category}' or count_each(gear, row.equipped"
            f" and row.armor_category == '{category}') > 0)"
        )
        add(
            f"ref(klass, 'name') == '' or ref(klass, '{category}_armor') > 0 or not {worn}",
            f"You are not trained in {category} armor.",
        )
    for category in ("simple", "martial", "advanced"):
        add(
            f"ref(klass, 'name') == '' or ref(klass, '{category}_weapons') == ''"
            f" or ref(klass, '{category}_weapons') > 0 or count_each(gear, row.equipped"
            f" and row.weapon_category == '{category}') == 0",
            f"You are not trained in {category} weapons.",
        )
    missing = [
        f"((contains(ref(klass, 'trained_skills'), '{s}') or contains(ref(background, 'skills'), '{s}'))"
        f" and {skill_rank(repr(s))} == 0)"
        for s in skills
    ]
    add(
        "not " + any_of(missing),
        "A skill your class or background trains is missing from your trained skills.",
    )
    add("level >= 7 or len(skills_master) == 0", "You can't be a master in a skill before 7th level.")
    add(
        "level >= 15 or len(skills_legendary) == 0",
        "You can't be legendary in a skill before 15th level.",
    )

    # Bulk and investment (REQ "Checker Bulk and Investment").
    add("bulk_carried <= bulk_limit", "You are encumbered: your Bulk is over your limit.")
    add("bulk_carried <= bulk_max", "You carry more than your maximum Bulk.", "error")
    add("invested_count <= 10", "You can invest no more than 10 items.")

    # Key ability (REQ "Checker Key Ability").
    add(
        "ref(klass, 'name') == '' or len(ref(klass, 'key_options')) == 0 or key_ability == ''"
        " or contains(ref(klass, 'key_options'), key_ability)",
        "Your key attribute is not one your class allows.",
    )
    return out


# --- writing ---------------------------------------------------------------

def build(sheet: dict, system: dict) -> dict:
    sheet = json.loads(json.dumps(sheet))
    types = sheet["content_types"]
    for type_name, props in creation_properties(system).items():
        if type_name not in types:
            types[type_name] = {**ITEM_TYPE, "fields": {}}
        types[type_name]["fields"].update(props)

    fields = sheet["fields"]
    for name, definition in new_fields().items():
        fields[name] = definition
    fields["key_ability"]["default_from"] = KEY_ABILITY_DEFAULT

    sheet["computed"].update(computed_values())
    sheet["validators"] = sheet["validators"][:KEPT_VALIDATORS] + validators(system)

    # The creator, the level-up prompt and the table actions.
    fields["level"].update({"min": 0, "default": 0})
    for section, key in (("fields", "default_from"), ("computed", "formula")):
        for definition in sheet[section].values():
            if isinstance(definition.get(key), str):
                definition[key] = at_least_first_level(definition[key])
    sheet["grimoire_min_version"] = "1.12.0"
    sheet["start_prompt"] = {"prompt": "create", "when": "level == 0"}
    sheet["prompts"] = {
        "create": create_prompt(),
        "level_up": level_up_prompt(system),
        "treat_wounds": treat_wounds_prompt(),
    }
    sheet["actions"] = actions()
    return _ordered(sheet)


# `level` 0 only says the creator hasn't run. A character saved before that, who
# never touched the old default of 1, reads 0 too, and must keep its 1st-level
# hit points, proficiencies and spell slots.
LEVEL = "max(1, level)"
_BARE_LEVEL = re.compile(r"(?<![\w.])(?<!max\(1, )level(?!\w)")


def at_least_first_level(formula: str) -> str:
    """The formula with the character's level read as 1 while it is still 0."""
    return _BARE_LEVEL.sub(LEVEL, formula)


# Where the creator's keys sit in the sheet, so the JSON reads top to bottom:
# what the sheet holds, then what it computes and checks, then what it asks.
_KEY_ORDER = [
    "$schema", "id", "name", "version", "system", "description", "author", "homepage",
    "license", "license_url", "attribution", "grimoire_min_version", "content_types",
    "fields", "computed", "name_field", "validators", "start_prompt", "prompts", "actions",
]


def _ordered(sheet: dict) -> dict:
    known = [key for key in _KEY_ORDER if key in sheet]
    rest = [key for key in sheet if key not in _KEY_ORDER]
    return {key: sheet[key] for key in known + rest}


# --- the creator (SPEC-0016 REQ "Creation Start Prompt", "Creation Ability
# Boosts", "Creation Skills, Feats and Spells") ------------------------------

ALL_ABILITIES = ",".join(ABILITIES)


def abilities_except(present: str) -> str:
    """An options formula: the six abilities, less those `present` holds."""
    parts = ", ".join(f"contains({present}, '{a}') ? '' : ',{a}'" for a in ABILITIES)
    return f"concat({parts})"


# A class is a caster by its `caster`, or by the older `spellcaster` flag
# where a pack has not been rebuilt with `caster` yet.
CASTER = "(answer.klass.caster == '' ? answer.klass.spellcaster : answer.klass.caster != 'none')"
TRADITION = "(answer.klass.tradition != '' ? answer.klass.tradition : answer.tradition)"


def on_tradition(entry: str, tradition: str) -> str:
    """Whether a spell is on a tradition's list, by `tradition_list` or the older text."""
    return (
        f"(len({entry}.tradition_list) > 0 ? contains({entry}.tradition_list, {tradition})"
        f" : contains({entry}.traditions, {tradition}))"
    )


ANCESTRY_ONE_FREE = "answer.ancestry_mode != 'free' and answer.ancestry.free_boosts == 1"
ANCESTRY_TWO_FREE = "answer.ancestry_mode == 'free' or answer.ancestry.free_boosts == 2"


def created_ability(a: str) -> str:
    """One ability's modifier after the creator's boosts and flaws."""
    return (
        f"(answer.ancestry_mode == 'free' ? 0 : (contains(answer.ancestry.boost_list, '{a}') ? 1 : 0)"
        f" - (contains(answer.ancestry.flaw_list, '{a}') ? 1 : 0))"
        f" + answer.ancestry_free.{a} + answer.ancestry_free_two.{a}"
        f" + (answer.background_choice == '{a}' ? 1 : 0) + answer.background_free.{a}"
        f" + (answer.key == '{a}' ? 1 : 0) + answer.free.{a}"
    )


def create_prompt() -> dict:
    cantrip = "(entry.kind == 'cantrip' or (entry.kind == '' and entry.rank == 0))"
    first_rank = "(entry.kind == 'spell' or entry.kind == '') and entry.rank == 1"
    steps = [
        {"key": "ancestry", "type": "entry", "page": "ancestry", "label": "Ancestry",
         "content_type": "ancestry"},
        {"key": "heritage", "type": "entry", "page": "ancestry", "label": "Heritage",
         "content_type": "heritage",
         "filter": "entry.ancestry == answer.ancestry.name or entry.ancestry == 'Versatile'"},
        {"key": "background", "type": "entry", "page": "background", "label": "Background",
         "content_type": "background"},
        {"key": "klass", "type": "entry", "page": "klass", "label": "Class",
         "content_type": "class"},
        {"key": "key", "type": "select", "page": "klass", "label": "Key attribute",
         "options": (
             f"len(answer.klass.key_options) > 0 ? answer.klass.key_options : '{ALL_ABILITIES}'"
         )},
        {"key": "ancestry_mode", "type": "select", "page": "boosts", "label": "Ancestry boosts",
         "options": [
             {"value": "standard", "label": "The ancestry's boosts and flaw"},
             {"value": "free", "label": "Two free boosts, no flaw"},
         ]},
        {"key": "ancestry_free", "type": "distribute", "page": "boosts",
         "label": "Ancestry free boost", "visible_if": ANCESTRY_ONE_FREE,
         "options": abilities_except("answer.ancestry.boost_list"), "patterns": ["1"]},
        {"key": "ancestry_free_two", "type": "distribute", "page": "boosts",
         "label": "Ancestry free boosts", "visible_if": ANCESTRY_TWO_FREE,
         "options": (
             f"answer.ancestry_mode == 'free' ? '{ALL_ABILITIES}'"
             f" : {abilities_except('answer.ancestry.boost_list')}"
         ),
         "patterns": ["1,1"]},
        {"key": "background_choice", "type": "select", "page": "boosts",
         "label": "Background boost",
         "options": (
             "len(answer.background.boost_choices) > 0 ? answer.background.boost_choices"
             f" : '{ALL_ABILITIES}'"
         )},
        {"key": "background_free", "type": "distribute", "page": "boosts",
         "label": "Background free boost", "visible_if": "answer.background.free_boosts != 0",
         "options": abilities_except("answer.background_choice"), "patterns": ["1"]},
        {"key": "free", "type": "distribute", "page": "boosts", "label": "Four free boosts",
         "options": ABILITIES, "patterns": ["1,1,1,1"]},
        {"key": "skills", "type": "choose", "page": "skills",
         "label": "Trained skills from Intelligence", "target": "skills_trained",
         "count": f"max(0, {created_ability('intelligence')})"},
        {"key": "ancestry_feat", "type": "entry", "page": "feats", "label": "Ancestry feat",
         "content_type": "feat", "filters": {"category": "Ancestry", "level": 1},
         "filter": (
             "contains(entry.traits, answer.ancestry.name)"
             " or (answer.heritage.name != '' and contains(entry.traits, answer.heritage.name))"
         )},
        {"key": "class_feat", "type": "entry", "page": "feats", "label": "Class feat",
         "content_type": "feat", "filters": {"category": "Class", "level": 1},
         "filter": "contains(entry.traits, answer.klass.name)",
         "visible_if": (
             "len(answer.klass.progression) == 0 or at(answer.klass.progression, 0, 'class_feat')"
         )},
        {"key": "tradition", "type": "select", "page": "spells", "label": "Spell tradition",
         "options": ["Arcane", "Divine", "Occult", "Primal"],
         "visible_if": f"{CASTER} and answer.klass.tradition == ''"},
        {"key": "cantrips", "type": "entries", "page": "spells", "label": "Cantrips",
         "content_type": "spell", "count": 5, "visible_if": CASTER,
         "filter": f"{cantrip} and {on_tradition('entry', TRADITION)}"},
        {"key": "spells", "type": "entries", "page": "spells", "label": "1st-rank spells",
         "content_type": "spell", "count": 2, "visible_if": CASTER,
         "filter": f"{first_rank} and {on_tradition('entry', TRADITION)}"},
    ]
    apply = [{"set": "ancestry_boost_mode", "to": "answer.ancestry_mode"}]
    apply += [{"set": a, "to": created_ability(a)} for a in ABILITIES]
    apply += [
        {"set": "key_ability", "to": "answer.key"},
        {"set": "spell_tradition", "to": f"{CASTER} ? {TRADITION} : spell_tradition"},
        {"set": "hp_current",
         "to": f"answer.ancestry.hp + answer.klass.hp_per_level + ({created_ability('constitution')})"},
        {"set": "level", "to": "1"},
        {"add": "skills_trained", "values": "answer.skills"},
        {"pick": "ancestry", "entry": "answer.ancestry"},
        {"pick": "heritage", "entry": "answer.heritage"},
        {"pick": "background", "entry": "answer.background"},
        {"pick": "klass", "entry": "answer.klass"},
        {"pick": "feats", "entry": "answer.ancestry_feat"},
        {"pick": "feats", "entry": "answer.class_feat"},
        {"pick": "spells", "entry": "answer.cantrips"},
        {"pick": "spells", "entry": "answer.spells"},
    ]
    return {
        "label": "Create your character",
        "paged": True,
        "pages": {
            "ancestry": {"label": "Ancestry and heritage"},
            "background": {"label": "Background"},
            "klass": {"label": "Class"},
            "boosts": {"label": "Attribute boosts"},
            "skills": {"label": "Skills"},
            "feats": {"label": "Feats"},
            "spells": {"label": "Spells"},
        },
        "steps": steps,
        "apply": apply,
    }


# --- level up (SPEC-0016 REQ "Level-Up Prompt", "Partial Boosts") ------------

PROGRESSION = "ref(klass, 'progression')"


def next_row(flag: str) -> str:
    """The new level's progression flag: row `level` is level + 1, counted from 0."""
    return f"at({PROGRESSION}, level, '{flag}')"


BOOSTS_SHOWN = (
    f"len({PROGRESSION}) > 0 ? {next_row('ability_boosts')}"
    " : (level == 4 or level == 9 or level == 14 or level == 19)"
)
LEVEL_UP_CASTER = "(ref(klass, 'caster') == '' ? is_caster : ref(klass, 'caster') != 'none')"


def raised(a: str) -> str:
    """An ability after a level's boosts: +1, or a partial boost at +4 and up."""
    return f"answer.boosts.{a} > 0 ? ({a} >= 4 ? ({a}_partial ? {a} + 1 : {a}) : {a} + 1) : {a}"


def partial(a: str) -> str:
    return f"answer.boosts.{a} > 0 and {a} >= 4 ? not {a}_partial : {a}_partial"


def level_up_prompt(system: dict) -> dict:
    feat_step = lambda key, label, flag, extra: {  # noqa: E731
        "key": key, "type": "entry", "page": "feats", "label": label, "content_type": "feat",
        "visible_if": f"len({PROGRESSION}) > 0 and {next_row(flag)}",
        "filter": f"entry.level <= level + 1 and {extra}",
    }
    steps = [
        {"key": "hp", "type": "number", "page": "hp", "label": "Hit points gained",
         "default": "ref(klass, 'hp_per_level') + constitution",
         "average": "ref(klass, 'hp_per_level') + constitution", "min": 1},
        {"key": "boosts", "type": "distribute", "page": "boosts", "label": "Four attribute boosts",
         "visible_if": BOOSTS_SHOWN, "options": ABILITIES, "patterns": ["1,1,1,1"]},
        {"key": "skill_increase", "type": "select", "page": "skills", "label": "Skill increase",
         "visible_if": f"len({PROGRESSION}) > 0 and {next_row('skill_increase')}",
         "options": system["skills"]},
        feat_step("class_feat", "Class feat", "class_feat",
                  "(entry.category == 'Class' or entry.category == 'Archetype')"),
        feat_step("skill_feat", "Skill feat", "skill_feat", "entry.category == 'Skill'"),
        feat_step("general_feat", "General feat", "general_feat",
                  "(entry.category == 'General' or entry.category == 'Skill')"),
        feat_step("ancestry_feat", "Ancestry feat", "ancestry_feat",
                  "entry.category == 'Ancestry' and (contains(entry.traits, ref(ancestry, 'name'))"
                  " or (ref(heritage, 'name') != '' and contains(entry.traits, ref(heritage, 'name'))))"),
        {"key": "spells", "type": "entries", "page": "spells", "label": "New spells",
         "content_type": "spell", "count": 2, "visible_if": LEVEL_UP_CASTER,
         "filter": (
             "(entry.kind == 'spell' or (entry.kind == '' and entry.rank > 0))"
             f" and entry.rank <= (len({PROGRESSION}) > 0 ? {next_row('max_rank')}"
             " : min(10, ceil((level + 1) / 2)))"
             f" and {on_tradition('entry', 'spell_tradition')}"
         )},
    ]
    rank = skill_rank("answer.skill_increase")
    apply = [
        {"set": "level", "to": "min(20, level + 1)"},
        {"set": "hp_current", "to": "hp_current + answer.hp"},
    ]
    for a in ABILITIES:
        apply.append({"set": a, "to": raised(a)})
        apply.append({"set": f"{a}_partial", "to": partial(a)})
    for field, current in (
        ("skills_trained", 0), ("skills_expert", 1), ("skills_master", 2), ("skills_legendary", 3)
    ):
        apply.append({"add": field, "values": f"{rank} == {current} ? answer.skill_increase : ''"})
    apply += [
        {"pick": "feats", "entry": f"answer.{key}"}
        for key in ("class_feat", "skill_feat", "general_feat", "ancestry_feat")
    ]
    apply += [
        {"pick": "spells", "entry": "answer.spells"},
        {"grant": "features", "from": next_row("feature_ids"), "names": next_row("feature_names"),
         "carry": {"origin": "ref(klass, 'name')"}, "source": "klass"},
    ]
    return {
        "label": "Level up",
        "paged": True,
        "pages": {
            "hp": {"label": "Hit points"},
            "boosts": {"label": "Attribute boosts"},
            "skills": {"label": "Skill increase"},
            "feats": {"label": "Feats"},
            "spells": {"label": "Spells"},
        },
        "steps": steps,
        "apply": apply,
    }


def treat_wounds_prompt() -> dict:
    return {
        "label": "Treat wounds",
        "steps": [{"key": "healed", "type": "number", "label": "Hit points healed",
                   "default": "0", "min": 0}],
        "apply": [{"set": "hp_current", "to": "min(hp_max, hp_current + answer.healed)"}],
    }


# --- table actions (SPEC-0016 REQ "Rest and Table Actions") -----------------

REST_HP = f"hp_current + max(1, constitution) * {LEVEL}"


def actions() -> list[dict]:
    rest = [{"set": "hp_current", "to": f"min(hp_max, {REST_HP})"}]
    rest += [{"set": f"slots_{n}_used", "to": "0"} for n in range(1, 11)]
    rest += [
        {"set": "focus_used", "to": "0"},
        {"set": "doomed", "to": "max(0, doomed - 1)"},
        {"set": "wounded", "to": f"{REST_HP} >= hp_max ? 0 : wounded"},
    ]
    return [
        {"name": "rest", "label": "Rest for the night", "steps": rest},
        {"name": "refocus", "label": "Refocus",
         "steps": [{"set": "focus_used", "to": "max(0, focus_used - 1)"}]},
        {"name": "hero_point_gain", "label": "Gain a Hero Point",
         "steps": [{"set": "hero_points", "to": "min(3, hero_points + 1)"}]},
        {"name": "hero_point_spend", "label": "Spend a Hero Point",
         "steps": [{"set": "hero_points", "to": "max(0, hero_points - 1)"}]},
        {"name": "recover", "label": "Recover from dying",
         "confirm": "Recover from dying? Your wounded value goes up by 1.",
         "steps": [{"set": "dying", "to": "0"}, {"set": "wounded", "to": "wounded + 1"}]},
        {"name": "treat_wounds", "label": "Treat wounds", "steps": [{"prompt": "treat_wounds"}]},
        {"name": "level_up", "label": "Level up", "steps": [{"prompt": "level_up"}]},
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if a sheet is out of date")
    args = parser.parse_args()
    stale = []
    for sheet_id, system in SYSTEMS.items():
        path = REPO / "character-sheets" / sheet_id / f"{sheet_id}.json"
        current = path.read_text(encoding="utf-8")
        built = json.dumps(build(json.loads(current), system), indent=2, ensure_ascii=False) + "\n"
        if built == current:
            print(f"{sheet_id}: up to date")
        elif args.check:
            stale.append(sheet_id)
        else:
            path.write_text(built, encoding="utf-8")
            print(f"{sheet_id}: written")
    if stale:
        print(f"Out of date: {', '.join(stale)}. Run python3 scripts/build_pf2e_sf2e_checker.py.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
