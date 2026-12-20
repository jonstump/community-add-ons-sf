#!/usr/bin/env python3
"""Write the rules checker into the pathfinder-2e and starfinder-2e sheets.

The checker is the same for both systems except for the skill list, so it is
built here once and written into each sheet, rather than copied by hand: the
skill formulas list every skill by name, and a hand copy would drift.

What this script owns in each sheet's JSON:

- the creation-data properties the packs carry, in `content_types` (ancestry,
  background, class, feat, spell, and a sheet-level `item`);
- the `gear` list, the `<ability>_partial` checkboxes and `ancestry_boost_mode`;
- `key_ability`'s `default_from`;
- the checker's computed values, and every validator after the two the sheets
  already had.

It is idempotent: running it again writes the same files. The sheets' version
is not changed here; bump it in the same change.

    python3 scripts/build_pf2e_sf2e_checker.py          # write both sheets
    python3 scripts/build_pf2e_sf2e_checker.py --check  # fail if out of date
"""
# Governing: ADR-0009 (creator and rules checker), SPEC-0016 REQ "One Build, Two Systems", REQ "Declared, Versioned and Indexed Together"
import argparse
import json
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
    return sheet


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
