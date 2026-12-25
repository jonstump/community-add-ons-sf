"""The pathfinder-2e and starfinder-2e creator, level-up prompt and actions.

Grimoire runs prompts and actions in the browser, so these tests evaluate their
formulas with Grimoire's own expression engine the way the browser does: a
step's `visible_if` and `options` read the answers so far, and `apply` reads
the sheet as the prompt opened plus the answers of the visible steps.
"""
# Governing: SPEC-0016 REQ "Creation Start Prompt", REQ "Creation Ability Boosts", REQ "Creation Skills, Feats and Spells", REQ "Level-Up Prompt", REQ "Partial Boosts", REQ "Rest and Table Actions", ADR-0009
import pytest

engine = pytest.importorskip("pf2e_sheet_engine")

SHEET_IDS = ["pathfinder-2e", "starfinder-2e"]
ABILITIES = ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]


def rows(**flags):
    out = []
    for level in range(1, 21):
        row = {"level": level, "feature_ids": f"feature-{level}", "feature_names": f"Feature {level}",
               "max_rank": flags.get("max_rank", lambda _: 0)(level)}
        for key in ("class_feat", "skill_feat", "general_feat", "ancestry_feat", "skill_increase"):
            row[key] = level in flags.get(key, ())
        row["ability_boosts"] = level in (5, 10, 15, 20)
        out.append(row)
    return out


LEVELS = dict(
    class_feat=(1, *range(2, 21, 2)), skill_feat=tuple(range(2, 21, 2)),
    general_feat=(3, 7, 11, 15, 19), ancestry_feat=(1, 5, 9, 13, 17),
    skill_increase=tuple(range(3, 21, 2)),
)
CASTER_RANKS = dict(max_rank=lambda level: min(10, -(-level // 2)), **LEVELS)

ENTRIES = {
    "dwarf": {"name": "Dwarf", "hp": 10, "boost_list": ["constitution", "wisdom"],
              "free_boosts": 1, "flaw_list": ["charisma"]},
    "human": {"name": "Human", "hp": 8, "boost_list": [], "free_boosts": 2, "flaw_list": []},
    "acolyte": {"name": "Acolyte", "boost_choices": ["intelligence", "wisdom"], "free_boosts": 1},
    "cleric": {"name": "Cleric", "hp_per_level": 8, "key_options": ["wisdom"],
               "tradition": "Divine", "caster": "full", "progression": rows(**CASTER_RANKS)},
    "wizard": {"name": "Wizard", "hp_per_level": 6, "key_options": ["intelligence"],
               "tradition": "Arcane", "caster": "full", "progression": rows(**CASTER_RANKS)},
    "witch": {"name": "Witch", "hp_per_level": 6, "key_options": ["intelligence"],
              "tradition": "", "caster": "full", "progression": rows(**CASTER_RANKS)},
    "fighter": {"name": "Fighter", "hp_per_level": 10, "key_options": ["strength", "dexterity"],
                "tradition": "", "caster": "none", "spellcaster": True,
                "progression": rows(**LEVELS)},
}


def answer(entry_id):
    """An `entry` step's answer: the entry's properties plus `_ref`."""
    return {**ENTRIES[entry_id], "_ref": entry_id}


@pytest.fixture(scope="module", params=SHEET_IDS)
def sheet(request):
    return engine.raw_sheet(request.param)


def context(data, answers=None, **extra):
    found = {**data, "_entries": dict(ENTRIES), **extra}
    if answers is not None:
        found["answer"] = answers
    return found


def step(prompt, key):
    return next(s for s in prompt["steps"] if s["key"] == key)


def shown(prompt, key, data, answers):
    condition = step(prompt, key).get("visible_if")
    return not condition or bool(engine.evaluate(condition, context(data, answers)))


def options(prompt, key, data, answers):
    found = step(prompt, key)["options"]
    if isinstance(found, list):
        return [o["value"] if isinstance(o, dict) else o for o in found]
    value = engine.evaluate(found, context(data, answers))
    if isinstance(value, str):
        return [part.strip() for part in value.split(",") if part.strip()]
    return list(value)


def visible_answers(prompt, data, answers):
    """The answers apply reads: those of the steps showing, as Grimoire keeps them."""
    kept = {}
    for each in prompt["steps"]:
        if each["key"] in answers and shown(prompt, each["key"], data, kept):
            kept[each["key"]] = answers[each["key"]]
    return kept


def apply_sets(prompt, data, answers):
    """What a prompt's `set` and `add` writes give, for these answers."""
    ctx = context(data, visible_answers(prompt, data, answers))
    out = {}
    for write in prompt["apply"]:
        if "set" in write:
            out[write["set"]] = engine.evaluate(write["to"], ctx)
        elif "add" in write:
            value = engine.evaluate(write["values"], ctx)
            if value:
                out.setdefault(write["add"], []).extend(value if isinstance(value, list) else [value])
    return out


def run_action(sheet, name, data):
    action = next(a for a in sheet["actions"] if a["name"] == name)
    ctx = context(data)
    return {w["set"]: engine.evaluate(w["to"], ctx) for w in action["steps"] if "set" in w}


# --- the start prompt ------------------------------------------------------

def test_new_character_opens_the_creator(sheet):
    start = sheet["start_prompt"]
    assert start["prompt"] == "create"
    assert engine.evaluate(start["when"], {"level": 0})
    assert not engine.evaluate(start["when"], {"level": 3})
    assert sheet["fields"]["level"]["min"] == 0 and sheet["fields"]["level"]["default"] == 0
    assert sheet["prompts"]["create"]["steps"][0]["page"] == "ancestry"


# Governing: SPEC-0016 REQ "Creation Start Prompt"
@pytest.mark.parametrize("sheet_id", SHEET_IDS)
@pytest.mark.parametrize("klass", ["fighter", "wizard"])
def test_an_untouched_level_still_gives_first_level_numbers(sheet_id, klass):
    # A character saved while `level` defaulted to 1 stores no level, so it now
    # reads 0. Its numbers must not drop below 1st level's.
    from backend.services.characters.schema import _build_context

    loaded = engine.load_sheet(sheet_id)
    data = {"klass": {"_ref": klass}, "constitution": 2, "dexterity": 2, "ac_prof": 2,
            "fortitude_prof": 4, "class_dc_prof": 2, "spell_prof": 2,
            "skills_trained": ["Arcana"], "lore_1_prof": 2}
    at_first = {**data, "level": 1}
    untouched, first = (_build_context(loaded, d, ENTRIES) for d in (data, at_first))
    assert untouched.pop("level") == 0 and first.pop("level") == 1
    fields = [name for name in loaded["fields"] if name in first]
    assert {n: untouched[n] for n in fields} == {n: first[n] for n in fields}
    assert first["hp_max"] > 0
    computed = engine.computed(loaded, at_first, ENTRIES)
    assert engine.computed(loaded, data, ENTRIES) == computed
    assert computed["armor_class"] == 15


def test_creator_pages_in_order(sheet):
    pages = []
    for each in sheet["prompts"]["create"]["steps"]:
        if each["page"] not in pages:
            pages.append(each["page"])
    assert pages == ["ancestry", "background", "klass", "boosts", "skills", "feats", "spells"]


def test_heritage_list_narrowed(sheet):
    flt = step(sheet["prompts"]["create"], "heritage")["filter"]
    answers = {"ancestry": {"name": "Elf"}}
    assert engine.evaluate(flt, {"answer": answers, "entry": {"ancestry": "Elf"}})
    assert engine.evaluate(flt, {"answer": answers, "entry": {"ancestry": "Versatile"}})
    assert not engine.evaluate(flt, {"answer": answers, "entry": {"ancestry": "Dwarf"}})


STANDARD_DWARF = {
    "ancestry": answer("dwarf"), "ancestry_mode": "standard", "ancestry_free": {"strength": 1},
    "background": answer("acolyte"), "background_choice": "wisdom",
    "background_free": {"strength": 1}, "klass": answer("cleric"), "key": "wisdom",
    "free": {"strength": 1, "constitution": 1, "wisdom": 1, "intelligence": 1},
}


def test_standard_dwarf_boosts(sheet):
    found = apply_sets(sheet["prompts"]["create"], {"level": 0}, STANDARD_DWARF)
    assert {a: found[a] for a in ABILITIES} == {
        "strength": 3, "dexterity": 0, "constitution": 2,
        "intelligence": 1, "wisdom": 4, "charisma": -1,
    }
    assert found["key_ability"] == "wisdom"
    assert found["ancestry_boost_mode"] == "standard"
    assert found["level"] == 1
    assert found["spell_tradition"] == "Divine"
    assert found["hp_current"] == 10 + 8 + 2


def test_creation_picks_the_entries(sheet):
    picks = [(w["pick"], w["entry"]) for w in sheet["prompts"]["create"]["apply"] if "pick" in w]
    for field, key in (("ancestry", "ancestry"), ("heritage", "heritage"),
                       ("background", "background"), ("klass", "klass")):
        assert (field, f"answer.{key}") in picks


def test_alternative_ancestry_boosts(sheet):
    prompt = sheet["prompts"]["create"]
    answers = {**STANDARD_DWARF, "ancestry_mode": "free",
               "ancestry_free_two": {"strength": 1, "charisma": 1}}
    assert not shown(prompt, "ancestry_free", {}, answers)
    assert shown(prompt, "ancestry_free_two", {}, answers)
    assert options(prompt, "ancestry_free_two", {}, answers) == ABILITIES
    found = apply_sets(prompt, {"level": 0}, answers)
    assert found["ancestry_boost_mode"] == "free"
    assert found["charisma"] == 1  # boosted, and no flaw
    assert found["constitution"] == 1  # no fixed ancestry boost in free mode


def test_ancestry_free_boost_skips_the_fixed_boosts(sheet):
    prompt = sheet["prompts"]["create"]
    assert options(prompt, "ancestry_free", {}, STANDARD_DWARF) == [
        "strength", "dexterity", "intelligence", "charisma"]
    human = {**STANDARD_DWARF, "ancestry": answer("human")}
    assert not shown(prompt, "ancestry_free", {}, human)
    assert shown(prompt, "ancestry_free_two", {}, human)


def test_same_ability_twice_from_the_background_refused(sheet):
    prompt = sheet["prompts"]["create"]
    assert "wisdom" not in options(prompt, "background_free", {}, STANDARD_DWARF)
    assert options(prompt, "background_choice", {}, STANDARD_DWARF) == ["intelligence", "wisdom"]


def test_skill_count_follows_intelligence(sheet):
    count = step(sheet["prompts"]["create"], "skills")["count"]
    assert engine.evaluate(count, context({}, STANDARD_DWARF)) == 1
    low = {**STANDARD_DWARF, "free": {"strength": 1, "constitution": 1, "wisdom": 1, "dexterity": 1}}
    assert engine.evaluate(count, context({}, low)) == 0


def test_wizard_spells(sheet):
    prompt = sheet["prompts"]["create"]
    wizard = {**STANDARD_DWARF, "klass": answer("wizard")}
    assert shown(prompt, "cantrips", {}, wizard)
    assert not shown(prompt, "tradition", {}, wizard)
    cantrips = step(prompt, "cantrips")["filter"]
    arcane = {"kind": "cantrip", "rank": 0, "tradition_list": ["Arcane", "Occult"]}
    divine = {"kind": "cantrip", "rank": 0, "tradition_list": ["Divine"]}
    assert engine.evaluate(cantrips, {"answer": wizard, "entry": arcane})
    assert not engine.evaluate(cantrips, {"answer": wizard, "entry": divine})
    spells = step(prompt, "spells")["filter"]
    assert engine.evaluate(spells, {"answer": wizard, "entry": {**arcane, "kind": "spell", "rank": 1}})
    assert not engine.evaluate(spells, {"answer": wizard, "entry": {**arcane, "kind": "spell", "rank": 2}})


def test_fighter_skips_spells(sheet):
    prompt = sheet["prompts"]["create"]
    fighter = {**STANDARD_DWARF, "klass": answer("fighter"), "cantrips": [{"_ref": "x"}]}
    assert not shown(prompt, "cantrips", {}, fighter)
    assert not shown(prompt, "spells", {}, fighter)
    assert "cantrips" not in visible_answers(prompt, {}, fighter)


def test_witch_chooses_a_tradition(sheet):
    prompt = sheet["prompts"]["create"]
    witch = {**STANDARD_DWARF, "klass": answer("witch"), "tradition": "Occult"}
    assert shown(prompt, "tradition", {}, witch)
    cantrips = step(prompt, "cantrips")["filter"]
    occult = {"kind": "cantrip", "rank": 0, "tradition_list": ["Occult"]}
    assert engine.evaluate(cantrips, {"answer": witch, "entry": occult})
    assert apply_sets(prompt, {"level": 0}, witch)["spell_tradition"] == "Occult"


# --- level up --------------------------------------------------------------

def level_one_fighter(**changes):
    data = {"level": 1, "klass": {"_ref": "fighter"}, "constitution": 2, "hp_current": 22,
            "is_caster": False, "skills_trained": ["Athletics"], "skills_expert": [],
            "skills_master": [], "skills_legendary": []}
    data.update({a: data.get(a, 0) for a in ABILITIES})
    data.update({f"{a}_partial": False for a in ABILITIES})
    data.update(changes)
    return data


def test_level_one_to_two_fighter(sheet):
    prompt = sheet["prompts"]["level_up"]
    data = level_one_fighter()
    hp = step(prompt, "hp")
    assert engine.evaluate(hp["default"], context(data)) == 12
    assert engine.evaluate(hp["average"], context(data)) == 12
    assert shown(prompt, "class_feat", data, {}) and shown(prompt, "skill_feat", data, {})
    assert not shown(prompt, "ancestry_feat", data, {})
    assert not shown(prompt, "boosts", data, {})
    assert not shown(prompt, "spells", data, {})
    found = apply_sets(prompt, data, {"hp": 12})
    assert found["level"] == 2 and found["hp_current"] == 34
    grant = next(w for w in prompt["apply"] if "grant" in w)
    assert grant["source"] == "klass"
    assert engine.evaluate(grant["from"], context(data)) == "feature-2"
    assert engine.evaluate(grant["carry"]["origin"], context(data)) == "Fighter"


def test_level_four_to_five_boosts(sheet):
    prompt = sheet["prompts"]["level_up"]
    assert shown(prompt, "boosts", level_one_fighter(level=4), {})
    assert step(prompt, "boosts")["patterns"] == ["1,1,1,1"]
    assert not shown(prompt, "boosts", level_one_fighter(level=2), {})


def test_skill_increase_goes_up_one_tier(sheet):
    prompt = sheet["prompts"]["level_up"]
    data = level_one_fighter(level=2)
    assert shown(prompt, "skill_increase", data, {})
    assert apply_sets(prompt, data, {"skill_increase": "Athletics"})["skills_expert"] == ["Athletics"]
    assert apply_sets(prompt, data, {"skill_increase": "Stealth"})["skills_trained"] == ["Stealth"]


def test_first_partial_boost(sheet):
    prompt = sheet["prompts"]["level_up"]
    data = level_one_fighter(level=4, strength=4)
    found = apply_sets(prompt, data, {"boosts": {"strength": 1, "dexterity": 1,
                                                 "wisdom": 1, "charisma": 1}})
    assert found["strength"] == 4 and found["strength_partial"] is True
    assert found["dexterity"] == 1 and found["dexterity_partial"] is False


def test_second_partial_boost(sheet):
    prompt = sheet["prompts"]["level_up"]
    data = level_one_fighter(level=9, strength=4, strength_partial=True)
    found = apply_sets(prompt, data, {"boosts": {"strength": 1, "dexterity": 1,
                                                 "wisdom": 1, "charisma": 1}})
    assert found["strength"] == 5 and found["strength_partial"] is False


def test_caster_level_up_offers_spells_to_the_new_rank(sheet):
    prompt = sheet["prompts"]["level_up"]
    data = level_one_fighter(level=2, klass={"_ref": "wizard"}, spell_tradition="Arcane")
    assert shown(prompt, "spells", data, {})
    flt = step(prompt, "spells")["filter"]
    second = {"kind": "spell", "rank": 2, "tradition_list": ["Arcane"]}
    assert engine.evaluate(flt, context(data, {}, entry=second))
    assert not engine.evaluate(flt, context(data, {}, entry={**second, "rank": 3}))
    assert not engine.evaluate(flt, context(data, {}, entry={**second, "tradition_list": ["Divine"]}))


# --- actions ---------------------------------------------------------------

def test_rest_restores(sheet):
    data = {"level": 3, "constitution": 1, "hp_current": 10, "hp_max": 30, "slots_1_used": 2,
            "focus_used": 1, "doomed": 1, "wounded": 1}
    found = run_action(sheet, "rest", data)
    assert found["hp_current"] == 13
    assert found["slots_1_used"] == 0 and found["focus_used"] == 0 and found["doomed"] == 0
    assert found["wounded"] == 1


def test_rest_with_negative_constitution(sheet):
    data = {"level": 2, "constitution": -1, "hp_current": 5, "hp_max": 30}
    assert run_action(sheet, "rest", data)["hp_current"] == 7


def test_rest_to_full_clears_wounded(sheet):
    data = {"level": 5, "constitution": 3, "hp_current": 20, "hp_max": 30, "wounded": 2}
    found = run_action(sheet, "rest", data)
    assert found["hp_current"] == 30 and found["wounded"] == 0


def test_hero_points_and_refocus(sheet):
    assert run_action(sheet, "hero_point_gain", {"hero_points": 3})["hero_points"] == 3
    assert run_action(sheet, "hero_point_gain", {"hero_points": 1})["hero_points"] == 2
    assert run_action(sheet, "hero_point_spend", {"hero_points": 0})["hero_points"] == 0
    assert run_action(sheet, "refocus", {"focus_used": 0})["focus_used"] == 0


def test_recover_asks_first(sheet):
    action = next(a for a in sheet["actions"] if a["name"] == "recover")
    assert action["confirm"]
    assert run_action(sheet, "recover", {"dying": 2, "wounded": 1}) == {"dying": 0, "wounded": 2}


def test_treat_wounds_caps_at_max(sheet):
    prompt = sheet["prompts"]["treat_wounds"]
    assert apply_sets(prompt, {"hp_current": 25, "hp_max": 30}, {"healed": 9})["hp_current"] == 30


def test_level_up_action_opens_the_prompt(sheet):
    action = next(a for a in sheet["actions"] if a["name"] == "level_up")
    assert action["steps"] == [{"prompt": "level_up"}]
