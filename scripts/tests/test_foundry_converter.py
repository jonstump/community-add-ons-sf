"""Tests for the Foundry converter, `scripts/foundry-pf2e/import_pf2e.py`.

These cover the text the converter writes into the Pathfinder and Starfinder
content packs: what happens to a sentence that names the setting, how Foundry's
action ids and formulas read, and what makes a build stop.
"""
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def load_module(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, REPO / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


conv = load_module("import_pf2e", "scripts/foundry-pf2e/import_pf2e.py")


#: The real check, for the source tests at the end; every other test builds from a
#: fixture tree that is not a git checkout.
check_source = conv.check_source


@pytest.fixture(autouse=True)
def any_source(monkeypatch):
    monkeypatch.setattr(conv, "check_source", lambda source: "0" * 40)


# The language files are module state that `run` fills; every test starts empty.
@pytest.fixture(autouse=True)
def no_language_files(monkeypatch):
    monkeypatch.setattr(conv, "LANG", [])


@pytest.fixture(scope="module")
def sf2e():
    return conv.Reserved(conv.SYSTEMS["sf2e"]["terms"])


# --- which terms apply ------------------------------------------------------------


def test_starfinder_also_reserves_pathfinders_planes_and_afterlife(sf2e):
    for term in ("Boneyard", "Heaven", "Nirvana", "Outer Rifts", "Astral Plane", "Plane of Fire"):
        assert sf2e.search(f"a trip to the {term}"), term


def test_starfinder_reserves_aucturn_and_what_is_named_after_it(sf2e):
    assert sf2e.search("the planet Aucturn")
    assert sf2e.search("adamantine, aucturnite, and noqual")


def test_hell_is_reserved_but_not_the_bullet_hell_feat(sf2e):
    assert sf2e.search("sent to Hell")
    assert not sf2e.search("Bullet Hell")


def test_pathfinder_terms_do_not_include_starfinders():
    pf = conv.Reserved(conv.SYSTEMS["pf2e"]["terms"])
    assert not pf.search("the Drift")
    assert pf.search("the Boneyard")


# --- a sentence that states a rule keeps it ----------------------------------------


@pytest.mark.parametrize("before, after", [
    # an example in brackets
    ("Creatures anathema to your deity (such as undead for Pharasma or Sarenrae) take a -1 status penalty.",
     "Creatures anathema to your deity take a -1 status penalty."),
    # a trailing "such as"
    ("You gain the Additional Lore skill feat for one Lore skill of your choice, "
     "such as Oras Lore or Green Faith Lore.",
     "You gain the Additional Lore skill feat for one Lore skill of your choice."),
    # one of two conditions
    ("If Pharasma has decided that the creature's time has come (at the GM's discretion), or if the "
     "creature doesn't wish to return to life, this spell automatically fails.",
     "If the creature doesn't wish to return to life, this spell automatically fails."),
    ("If Pharasma has decided that the target's time has come or the target doesn't wish to return, "
     "this ritual automatically fails.",
     "If the target doesn't wish to return, this ritual automatically fails."),
    # a clause tacked on after the rule
    ("You gain the Additional Lore feat, and you learn Morandomandranan, the original language "
     "that was suppressed by the Veskarium.",
     "You gain the Additional Lore feat, and you learn Morandomandranan."),
    # the last item
    ("You're trained in the Piloting skill and the Drift Lore skill.",
     "You're trained in the Piloting skill."),
    ("If you roll a success against an effect from a creature with the kucharn trait or a creature "
     "that you know is allied with the Swarm, you get a critical success instead.",
     "If you roll a success against an effect from a creature with the kucharn trait, "
     "you get a critical success instead."),
    # an item in the middle of a list
    ("Add the following precious materials: adamantine (standard-grade), aucturnite, and noqual.",
     "Add the following precious materials: adamantine (standard-grade), and noqual."),
    # a participle
    ("The time spent in the Boneyard leaves the target Clumsy 2 for 1 week.",
     "The time leaves the target Clumsy 2 for 1 week."),
    ("Their time in the Boneyard has left them temporarily debilitated.",
     "Their time has left them temporarily debilitated."),
    # the first of two clauses
    ("You gain Azlanti as a bonus language, and you can select ancestry feats from the human ancestry.",
     "You can select ancestry feats from the human ancestry."),
    # an opening phrase before the subject
    ("A favored weapon of the Corpse Fleet, the head of this 2-foot flail crackles.",
     "The head of this 2-foot flail crackles."),
])
def test_only_the_phrase_naming_the_setting_goes(sf2e, before, after):
    assert sf2e.scrub(before) == after


def test_a_rule_that_cannot_be_cleaned_leaves_the_entry_out(sf2e):
    for sentence in ("While you're in the Drift, you gain the cosmic trait.",
                     "You gain a +1 circumstance bonus on Society checks to Recall Knowledge about Verces.",
                     "You gain Entropy Strike and Skyfire Wings as 3rd-rank occult innate spells."):
        with pytest.raises(conv.RuleLost) as lost:
            sf2e.scrub("A first sentence.\n" + sentence)
        assert lost.value.sentence == sentence


def test_colour_naming_the_setting_is_dropped(sf2e):
    body = "You gain a +1 status bonus to Will saves.\n\nYour ancestors fled the Swarm long ago."
    assert sf2e.scrub(body) == "You gain a +1 status bonus to Will saves."


def test_an_example_naming_the_setting_is_dropped_not_a_lost_rule(sf2e):
    body = ("You gain a +1 bonus. For example, if you were making an Abadarcorp travel suit, "
            "the GM might give you half your bonus.")
    assert sf2e.scrub(body) == "You gain a +1 bonus."


@pytest.mark.parametrize("sentence", [
    "A creature within 30 feet of the Swarm, the target takes 2d6 fire damage.",
    "An ally who worships Pharasma, the target gains a +1 status bonus.",
])
def test_an_opening_phrase_that_scopes_a_rule_is_kept(sf2e, sentence):
    with pytest.raises(conv.RuleLost):
        sf2e.scrub("A first sentence.\n" + sentence)


def test_a_phrase_that_scopes_a_rule_is_not_removed_to_widen_it(sf2e):
    # Dropping "about Verces" would turn a narrow bonus into a general one.
    with pytest.raises(conv.RuleLost):
        sf2e.scrub("You gain a +1 circumstance bonus on checks about Verces and verthanis.")


def test_an_entry_left_with_colour_and_no_rule_is_left_out(sf2e):
    # Neither rule sentence has a rule keyword, so each is dropped as colour;
    # what is left is colour and a heightened entry, so the rule is gone.
    body = ("In your mind's eye, you chart a path through the cosmos. If you're in Pact Worlds "
            "space, you know which direction to travel to reach the Starstone.\n\n"
            "Heightened (7th) You can instead know the direction to a familiar location.")
    with pytest.raises(conv.RuleLost) as lost:
        sf2e.scrub(body)
    assert lost.value.term == "Pact Worlds"


def test_colour_dropped_beside_a_rule_does_not_leave_the_entry_out(sf2e):
    body = "Your ancestors fled the Swarm. You can Stride twice."
    assert sf2e.scrub(body) == "You can Stride twice."


# Governing: SPEC-0014 REQ "Rules Text Only Under Reserved Material"
def test_creature_lore_drops_the_sentence_and_keeps_the_creature(sf2e):
    # A creature's prose is lore; its rules are the stat block. A sentence with
    # a number or "choose" in it is not a rule there, and nothing is left out.
    body = ("These beings choose 3 worthy souls from the Drift each year.\n\n"
            "They are tall and luminous. Few survive the Swarm.")
    assert sf2e.scrub(body, lore=True) == "They are tall and luminous."
    with pytest.raises(conv.RuleLost):
        sf2e.scrub(body)


# --- a build stops, or leaves an entry out ------------------------------------------


def foundry_feat(name: str, description: str) -> dict:
    return {"name": name, "system": {
        "publication": {"title": "Starfinder Player Core", "license": "ORC"},
        "description": {"value": description}, "level": {"value": 1}, "category": "general",
        "traits": {"value": [], "rarity": "common"}, "prerequisites": {"value": []},
        "actionType": {"value": "passive"}, "actions": {"value": None}}}


def foundry_tree(tmp_path: Path, *feats: dict) -> Path:
    directory = tmp_path / "packs" / "sf2e" / "feats"
    directory.mkdir(parents=True)
    for feat in feats:
        (directory / (feat["name"].lower().replace(" ", "-") + ".json")).write_text(json.dumps(feat))
    return tmp_path


def sf2e_config() -> dict:
    return {**conv.SYSTEMS["sf2e"], "reserved": conv.Reserved(conv.SYSTEMS["sf2e"]["terms"])}


def test_a_kept_entry_with_an_empty_description_fails_the_build(tmp_path, capsys):
    source = foundry_tree(tmp_path, foundry_feat("Empty Feat", "<p>The Drift is home to you.</p>"))
    with pytest.raises(SystemExit):
        conv.build(str(source), "sf2e", "Starfinder Player Core", sf2e_config(), {})
    error = capsys.readouterr().err
    assert "Empty Feat" in error and "empty" in error


def test_an_entry_that_loses_its_rule_is_left_out_and_listed(tmp_path):
    source = foundry_tree(
        tmp_path,
        foundry_feat("Walker", "<p>While you're in the Drift, you gain the cosmic trait.</p>"),
        foundry_feat("Plain Feat", "<p>You gain a +1 status bonus to Will saves.</p>"))
    out, omitted = conv.build(str(source), "sf2e", "Starfinder Player Core", sf2e_config(), {})
    assert [f["name"] for f in out["feat"]] == ["Plain Feat"]
    assert omitted == [("Walker", "feat", "rule names Drift")]


def test_a_feat_that_requires_one_left_out_for_its_rule_goes_with_it(tmp_path):
    follower = foundry_feat("Follow Up", "<p>You gain a +1 status bonus to Will saves.</p>")
    follower["system"]["prerequisites"] = {"value": [{"value": "Walker"}]}
    source = foundry_tree(
        tmp_path,
        foundry_feat("Walker", "<p>While you're in the Drift, you gain the cosmic trait.</p>"),
        follower)
    out, omitted = conv.build(str(source), "sf2e", "Starfinder Player Core", sf2e_config(), {})
    assert out["feat"] == []
    assert {name for name, _, _ in omitted} == {"Walker", "Follow Up"}


def test_a_prerequisite_that_excludes_a_left_out_entry_does_not_take_a_feat_with_it(tmp_path):
    # Reprogram Appearance is open to every living hologram but the one left out.
    open_to_others = foundry_feat("Open To Others", "<p>You gain a +1 status bonus to Will saves.</p>")
    open_to_others["system"]["prerequisites"] = {"value": [{"value": "You aren’t a Walker."}]}
    source = foundry_tree(
        tmp_path,
        foundry_feat("Walker", "<p>While you're in the Drift, you gain the cosmic trait.</p>"),
        open_to_others)
    out, omitted = conv.build(str(source), "sf2e", "Starfinder Player Core", sf2e_config(), {})
    assert [f["name"] for f in out["feat"]] == ["Open To Others"]
    assert omitted == [("Walker", "feat", "rule names Drift")]


def test_two_builds_take_their_denylist_from_their_own_config(tmp_path):
    # Nothing is read from a module-level copy: the same text filters differently
    # under each game's config.
    source = foundry_tree(tmp_path, foundry_feat("Plain Feat", "<p>You gain a +1 bonus. The Drift is vast.</p>"))
    sf, pf = sf2e_config(), {**conv.SYSTEMS["pf2e"], "reserved": conv.Reserved(conv.SYSTEMS["pf2e"]["terms"])}
    sf_out, _ = conv.build(str(source), "sf2e", "Starfinder Player Core", sf, {})
    pf_out, _ = conv.build(str(source), "sf2e", "Starfinder Player Core", pf, {})
    assert sf_out["feat"][0]["description"] == "You gain a +1 bonus."
    assert pf_out["feat"][0]["description"] == "You gain a +1 bonus. The Drift is vast."


def test_a_type_the_book_does_not_have_gets_no_file(tmp_path, monkeypatch):
    # Governing: SPEC-0010 REQ "Converter Configuration Only"
    # Galactic Ancestries has no classes, backgrounds or spells, so its pack holds
    # only the types the book has, rather than an empty file for each missing one.
    monkeypatch.setattr(conv, "ROOT", tmp_path)
    source = tmp_path / "foundry"
    directory = source / "packs" / "sf2e" / "feats"
    directory.mkdir(parents=True)
    # Governing: SPEC-0014 REQ "Error Handling Standards" (a listed creature
    #   directory must be checked out)
    (source / "packs" / "sf2e" / "alien-core-bestiary").mkdir()
    (directory / "galactic-feat.json").write_text(json.dumps({
        "name": "Galactic Feat", "system": {
            "publication": {"title": "Starfinder Galactic Ancestries", "license": "ORC"},
            "description": {"value": "<p>You gain a +1 status bonus to Will saves.</p>"},
            "level": {"value": 1}, "category": "general",
            "traits": {"value": [], "rarity": "common"}, "prerequisites": {"value": []},
            "actionType": {"value": "passive"}, "actions": {"value": None}}}))
    conv.run([str(source), "--system", "sf2e", "--book", "Starfinder Galactic Ancestries"])
    pack = tmp_path / "content-packs" / "sf2e-galactic-ancestries"
    assert {p.name for p in pack.glob("*.json")} == {"feat.json"}


# --- Foundry's own syntax ------------------------------------------------------------


@pytest.mark.parametrize("slug, name", [
    ("make-an-impression", "Make an Impression"),
    ("create-a-diversion", "Create a Diversion"),
    ("maneuver-in-flight", "Maneuver in Flight"),
    ("treat-wounds", "Treat Wounds"),
    ("subsist", "Subsist"),
])
def test_an_action_id_reads_as_the_actions_name(slug, name):
    assert conv.action_name(slug) == name
    assert conv.text(f"You can [[/act {slug}]].") == f"You can {name}."


def test_an_action_macro_keeps_its_label_and_drops_its_parameters():
    assert conv.text("[[/act treat-wounds]]{Treat Wounds}") == "Treat Wounds"
    assert conv.text("[[/act subsist variant=1 statistic=survival]]") == "Subsist"


def test_a_roll_macro_is_not_made_into_a_name():
    assert conv.text("Roll [[/r 1d20 #check]].") == "Roll 1d20."


@pytest.mark.parametrize("formula, words", [
    ("(@item.rank+1)d8", "(the spell's rank + 1)d8"),
    ("floor(@actor.level/2)d8", "(half your level, rounded down)d8"),
    ("ceil(@item.level/2)d6", "(half the spell's rank, rounded up)d6"),
    ("(@actor.level)d8", "(your level)d8"),
    ("3*@item.rank", "3 x the spell's rank"),
    ("max(@actor.level, 10)", "the higher of your level and 10"),
    ("ceil(@actor.level/2)", "(half your level, rounded up)"),
])
def test_a_foundry_formula_is_said_in_words(formula, words):
    assert conv._formula(formula, "spell") == words


def test_damage_with_a_formula_leaves_no_foundry_syntax():
    out = conv.text("takes @Damage[(floor(@actor.level/4)+1)d6[piercing]] damage, "
                    "and @Damage[(2d6+4)[fire]] and @Damage[@item.rank[bleed]]", "spell")
    assert not re.search(r"@|floor", out)
    assert "2d6+4 fire" in out
    assert "the spell's rank bleed" in out


def test_an_effect_item_link_is_not_text():
    assert conv.text("Cast it. @UUID[Compendium.pf2e.spell-effects.Item.Spell Effect: Bless]") == "Cast it."
    assert conv.text("Go. @UUID[Compendium.sf2e.feat-effects.Item.Effect: Take Cover]") == "Go."
    # but an ordinary item link keeps its name
    assert conv.text("@UUID[Compendium.pf2e.equipment-srd.Item.Healing Potion]") == "Healing Potion"
    # and a link with a label of its own is the label's words
    assert conv.text("is then @UUID[Compendium.pf2e.feat-effects.Item.Effect: Immunity]{immune} to it") == "is then immune to it"


@pytest.mark.parametrize("check, words", [
    ("@Check[reflex|against:soldier|basic|options:area-effect] save", "basic Reflex save"),
    ("@Check[fortitude|dc:20|basic] save", "DC 20 basic Fortitude save"),
    ("@Check[type:will|basic:true] save", "basic Will save"),
    ("@Check[reflex] save", "Reflex save"),
    # the text says "basic" and so does the check
    ("a basic @Check[fortitude|against:spell|basic] save", "a basic Fortitude save"),
])
def test_a_basic_check_keeps_its_save(check, words):
    assert conv.text(check) == words


def test_a_link_reads_as_its_label_or_its_name():
    journal = "@UUID[Compendium.pf2e.journals.JournalEntry.k.JournalEntryPage.w#arcane-schools]"
    # a rules-page link with a label of its own is words in the sentence
    assert conv.text(f"you choose your {journal}{{arcane school}}, which") == "you choose your arcane school, which"
    # but one without a label, or alone in its paragraph, points at the book
    assert conv.text(f"Read it. {journal}") == "Read it."
    assert conv.text(f"<p>You gain it.</p><p>{journal}{{Druid}}</p>") == "You gain it."
    # a bare link to a creature reads as its name
    assert conv.text("piloting a @UUID[Compendium.sf2e.rulebook-bestiaries.Actor.Hoverboard], you") == \
        "piloting a Hoverboard, you"


def test_an_ancestry_without_a_flaw_says_none():
    system = {"hp": 8, "size": "med", "speed": 25, "boosts": {"0": {"value": []}, "1": {"value": []}},
              "flaws": {"0": {"value": []}}, "languages": {"value": ["common"]}}
    assert "flaw" not in conv.ancestry_rules(system, conv.Reserved(conv.SYSTEMS["pf2e"]["terms"]))


# --- the converted packs --------------------------------------------------------------

# Governing: SPEC-0009 REQ "One Book, ORC Only" (pf2e-player-core-2 held to the same text checks)
# Governing: SPEC-0010 REQ "One Book, ORC Only" (sf2e-galactic-ancestries held to the same text checks)
# Governing: SPEC-0012 REQ "One Book, ORC Only" (sf2e-alien-core held to the same text checks)
# Governing: SPEC-0015 REQ "One Book, ORC Only" (the PF2E GM-side packs too)
PF2E_PACKS = ("pf2e-player-core", "pf2e-player-core-2", "pf2e-gm-core", "pf2e-monster-core",
              "pf2e-monster-core-2")
PACKS = PF2E_PACKS + ("sf2e-player-core", "sf2e-tech-core", "sf2e-galactic-ancestries",
                      "sf2e-gm-core", "sf2e-alien-core")


def pack_entries(pack: str):
    for path in sorted((REPO / "content-packs" / pack).glob("*.json")):
        if path.name != "_meta.json":
            for entry in json.loads(path.read_text()):
                yield path.stem, entry


@pytest.mark.parametrize("pack", PACKS)
def test_no_converted_text_carries_foundry_syntax(pack):
    for kind, entry in pack_entries(pack):
        description = entry.get("description") or ""
        assert not re.search(r"@(?:actor|item)\.|\b(?:floor|ceil|ternary|gte)\(|Effect: |basic Basic|\b(?:a|an|the|your|for) [,.]",
                             description), (kind, entry["name"])
        for slug_ in ("make-an-impression", "gather-information", "treat-wounds", "recall-knowledge",
                      "take-cover", "tumble-through", "high-jump", "long-jump", "identify-magic"):
            assert slug_ not in description, (kind, entry["name"], slug_)


@pytest.mark.parametrize("pack", PACKS)
def test_every_entry_carries_a_description(pack):
    for kind, entry in pack_entries(pack):
        if "description" in entry:
            assert entry["description"].strip(), (kind, entry["name"])


@pytest.mark.parametrize("pack", ["sf2e-player-core", "sf2e-tech-core", "sf2e-galactic-ancestries",
                                  "sf2e-gm-core", "sf2e-alien-core"])
def test_the_starfinder_packs_name_no_reserved_term(pack, sf2e):
    for kind, entry in pack_entries(pack):
        for field, value in entry.items():
            if isinstance(value, str):
                assert not sf2e.search(value), (kind, entry["name"], field)


# Governing: SPEC-0015 REQ "Rules Text Only Under Reserved Material"
@pytest.mark.parametrize("pack", PF2E_PACKS)
def test_the_pathfinder_packs_name_no_reserved_term(pack):
    pf2e = conv.Reserved(conv.SYSTEMS["pf2e"]["terms"])
    for kind, entry in pack_entries(pack):
        for field, value in entry.items():
            if isinstance(value, str):
                assert not pf2e.search(value), (kind, entry["name"], field)


# Governing: SPEC-0015 REQ "Combined Build With Stable Ids"
def test_the_pathfinder_packs_do_not_reuse_each_others_ids():
    ids = [{e["_id"] for _, e in pack_entries(p)} for p in PF2E_PACKS]
    for i, first in enumerate(ids):
        for second in ids[i + 1:]:
            assert not first & second


# Governing: SPEC-0015 REQ "Reference Types Reused"
def test_monster_core_2_declares_its_reference_types_as_the_earlier_packs_do():
    def types(pack):
        return json.loads((REPO / "content-packs" / pack / "_meta.json").read_text())["content_types"]
    meta = types("pf2e-monster-core-2")
    assert set(meta) == {"creature", "item", "hazard"}
    assert meta["creature"] == types("pf2e-monster-core")["creature"]
    assert meta["item"] == types("pf2e-gm-core")["item"]
    assert meta["hazard"] == types("pf2e-gm-core")["hazard"]


# Governing: SPEC-0015 REQ "Reference Types Reused" (scenario "The book's hazard")
def test_sportlebore_is_a_hazard_with_every_declared_field_and_not_a_creature():
    meta = json.loads((REPO / "content-packs" / "pf2e-monster-core-2" / "_meta.json").read_text())
    entries = list(pack_entries("pf2e-monster-core-2"))
    hazards = [e for kind, e in entries if kind == "hazard" and e["name"] == "Sportlebore"]
    assert len(hazards) == 1
    assert set(meta["content_types"]["hazard"]["fields"]) <= set(hazards[0])
    assert not [e for kind, e in entries if kind == "creature" and e["name"] == "Sportlebore"]


def test_the_starfinder_packs_do_not_reuse_each_others_ids():
    packs = ("sf2e-player-core", "sf2e-tech-core", "sf2e-galactic-ancestries", "sf2e-gm-core",
             "sf2e-alien-core")
    ids = [{e["_id"] for _, e in pack_entries(p)} for p in packs]
    for i, first in enumerate(ids):
        for second in ids[i + 1:]:
            assert not first & second


def test_the_gm_core_meta_declares_item_and_hazard():
    meta = json.loads((REPO / "content-packs" / "sf2e-gm-core" / "_meta.json").read_text())
    assert set(meta["content_types"]) == {"item", "hazard"}


# Governing: SPEC-0011 REQ "The item content type", SPEC-0013 REQ "Reference Types Reused From Starfinder"
@pytest.mark.parametrize("price, text", [
    ({"per": 10, "value": {"sp": 1}}, "1 sp per 10"),         # Arrows (10)
    ({"per": 5, "value": {"cp": 1}}, "1 cp per 5"),
    ({"per": 1000, "value": {"gp": 2, "sp": 5}}, "2 gp, 5 sp per 1,000"),
    ({"per": 1, "value": {"gp": 3, "sp": 2}}, "3 gp, 2 sp"),
    ({"value": {"gp": 3}}, "3 gp"),
    ({"per": 10, "value": {}}, ""),
    (None, ""),
])
def test_a_price_set_for_a_bundle_names_the_count(price, text):
    assert conv.price_text(price) == text


# Governing: SPEC-0012 REQ "The creature content type"
def test_the_alien_core_meta_declares_creature():
    meta = json.loads((REPO / "content-packs" / "sf2e-alien-core" / "_meta.json").read_text())
    assert set(meta["content_types"]) == {"creature"}
    creature = meta["content_types"]["creature"]
    assert creature["identity_field"] == "name"
    for field in ("name", "level", "size", "traits", "rarity", "ac", "hp", "hardness",
                  "speed", "str_mod", "dex_mod", "con_mod", "int_mod", "wis_mod", "cha_mod",
                  "perception", "senses", "initiative", "saves", "skills", "immunities",
                  "resistances", "weaknesses", "languages", "description"):
        assert field in creature["fields"], field


# --- build_index.py: an id may repeat across packs and types ---------------------------


def test_the_same_id_in_two_packs_or_two_types_is_valid(tmp_path, monkeypatch):
    build_index = load_module("build_index", "scripts/build_index.py")
    packs = tmp_path / "content-packs"
    meta = json.loads((REPO / "content-packs" / "sf2e-tech-core" / "_meta.json").read_text())
    for pack_id in ("one", "two"):
        directory = packs / pack_id
        directory.mkdir(parents=True)
        (directory / "_meta.json").write_text(json.dumps({**meta, "pack_id": pack_id,
                                                          "schema_id": "elsewhere", "content_types": {
                                                              "spell": {}, "feat": {}}}))
        (directory / "spell.json").write_text(json.dumps([{"_id": "fireball", "name": "Fireball"}]))
        (directory / "feat.json").write_text(json.dumps([{"_id": "fireball", "name": "Fireball"}]))
    shutil.copytree(REPO / "schema", tmp_path / "schema")
    monkeypatch.setattr(build_index, "ROOT", tmp_path)
    monkeypatch.setattr(build_index, "PACK_DIR", packs)
    monkeypatch.setattr(build_index, "SHEET_DIR", tmp_path / "character-sheets")
    _, errors = build_index.build_content_packs()
    assert not [e for e in errors if "also in" in e], errors


def test_an_id_repeated_inside_one_file_is_still_an_error(tmp_path, monkeypatch):
    build_index = load_module("build_index", "scripts/build_index.py")
    packs = tmp_path / "content-packs" / "one"
    packs.mkdir(parents=True)
    meta = json.loads((REPO / "content-packs" / "sf2e-tech-core" / "_meta.json").read_text())
    (packs / "_meta.json").write_text(json.dumps({**meta, "pack_id": "one", "schema_id": "elsewhere"}))
    (packs / "spell.json").write_text(json.dumps([{"_id": "a", "name": "A"}, {"_id": "a", "name": "B"}]))
    shutil.copytree(REPO / "schema", tmp_path / "schema")
    monkeypatch.setattr(build_index, "ROOT", tmp_path)
    monkeypatch.setattr(build_index, "PACK_DIR", tmp_path / "content-packs")
    monkeypatch.setattr(build_index, "SHEET_DIR", tmp_path / "character-sheets")
    _, errors = build_index.build_content_packs()
    assert any("twice" in e for e in errors), errors


# --- build_index.py: every entry property is declared by its content type -------------
# Governing: SPEC-0002 REQ "Content Declared by the Sheet"


def build_pack_with_class(tmp_path, monkeypatch, schema_id, extra, pack_types=None):
    """Build one pack holding a single pathfinder-2e class entry plus `extra`."""
    build_index = load_module("build_index", "scripts/build_index.py")
    directory = tmp_path / "content-packs" / "one"
    directory.mkdir(parents=True)
    meta = json.loads((REPO / "content-packs" / "pf2e-player-core" / "_meta.json").read_text())
    meta = {**meta, "pack_id": "one", "schema_id": schema_id}
    meta.pop("content_types", None)
    if pack_types:
        meta["content_types"] = pack_types
    (directory / "_meta.json").write_text(json.dumps(meta))
    (directory / "class.json").write_text(json.dumps(
        [{"_id": "fighter", "_source": "test", "name": "Fighter", **extra}]))
    shutil.copytree(REPO / "schema", tmp_path / "schema")
    sheets = tmp_path / "character-sheets"
    shutil.copytree(REPO / "character-sheets" / "pathfinder-2e", sheets / "pathfinder-2e")
    monkeypatch.setattr(build_index, "ROOT", tmp_path)
    monkeypatch.setattr(build_index, "PACK_DIR", tmp_path / "content-packs")
    monkeypatch.setattr(build_index, "SHEET_DIR", sheets)
    _, errors = build_index.build_content_packs()
    return errors


def test_an_undeclared_property_fails_naming_pack_type_and_property(tmp_path, monkeypatch):
    errors = build_pack_with_class(tmp_path, monkeypatch, "pathfinder-2e",
                                   {"stamina_per_level": 6})
    hits = [e for e in errors if "stamina_per_level" in e]
    assert hits, errors
    assert "'one'" in hits[0] and "'class'" in hits[0]


def test_declared_properties_pass(tmp_path, monkeypatch):
    errors = build_pack_with_class(tmp_path, monkeypatch, "pathfinder-2e", {})
    assert not [e for e in errors if "not declared" in e], errors


def test_a_sheet_outside_the_repo_skips_the_property_check(tmp_path, monkeypatch):
    errors = build_pack_with_class(tmp_path, monkeypatch, "elsewhere",
                                   {"stamina_per_level": 6})
    assert not [e for e in errors if "not declared" in e], errors


def test_the_sheet_declaration_wins_over_the_packs_for_the_same_type(tmp_path, monkeypatch):
    errors = build_pack_with_class(
        tmp_path, monkeypatch, "pathfinder-2e", {"stamina_per_level": 6},
        pack_types={"class": {"label": "Class", "identity_field": "name", "fields": {
            "name": {"type": "text", "label": "Name"},
            "stamina_per_level": {"type": "number", "label": "Stamina"}}}})
    assert [e for e in errors if "stamina_per_level" in e], errors


# --- Player Core 2: traditions, --book and a missing book -----------------------------
# Governing: SPEC-0009 REQ "Converter Configuration Only",
#   SPEC-0009 REQ "Combined Build With Stable Ids", SPEC-0009 REQ "Error Handling Standards"


def pf2e_config() -> dict:
    return {**conv.SYSTEMS["pf2e"], "reserved": conv.Reserved(conv.SYSTEMS["pf2e"]["terms"])}


def spellcasting_line(name: str) -> str:
    text = conv.class_rules(name, {"spellcasting": 1, "hp": 6}, pf2e_config())
    return next(line for line in text.split("\n\n") if line.startswith("Spellcasting"))


# Governing: SPEC-0013 REQ "Converter Configuration Only"
def test_gm_core_is_appended_after_the_player_books():
    assert list(conv.SYSTEMS["pf2e"]["books"].items()) == [
        ("Pathfinder Player Core", "pf2e-player-core"),
        ("Pathfinder Player Core 2", "pf2e-player-core-2"),
        ("Pathfinder GM Core", "pf2e-gm-core"),
        ("Pathfinder Monster Core", "pf2e-monster-core"),
        ("Pathfinder Monster Core 2", "pf2e-monster-core-2")]


# Governing: SPEC-0014 REQ "Converter Configuration",
#   SPEC-0015 REQ "Converter Configuration"
def test_the_bestiaries_are_read_as_a_list_in_book_order():
    assert list(conv.SYSTEMS["pf2e"]["books"])[-2:] == [
        "Pathfinder Monster Core", "Pathfinder Monster Core 2"]
    assert conv.creature_directories(conv.SYSTEMS["pf2e"]) == [
        "pathfinder-monster-core", "pathfinder-monster-core-2"]


# Governing: SPEC-0015 REQ "Converter Configuration"
def test_monster_core_2s_hazards_are_read_after_the_hazards_directory():
    assert conv.hazard_directories(conv.SYSTEMS["pf2e"]) == [
        "hazards", "pathfinder-monster-core-2"]


# Governing: SPEC-0015 REQ "Converter Configuration"
@pytest.mark.parametrize("cfg, directories", [
    ({"hazard_directories": ["a", "b"]}, ["a", "b"]),
    ({"hazard_directory": "alien-core-bestiary"}, ["alien-core-bestiary"]),
    ({}, ["hazards"])])
def test_hazard_directories_take_a_list_or_a_single_string(cfg, directories):
    assert conv.hazard_directories(cfg) == directories


# Governing: SPEC-0015 REQ "Converter Configuration"
def test_starfinders_single_hazard_directory_still_reads_as_one():
    assert conv.hazard_directories(conv.SYSTEMS["sf2e"]) == ["alien-core-bestiary"]


# Governing: SPEC-0015 REQ "Converter Configuration"
def test_hazards_from_each_directory_are_read_in_order(tmp_path):
    # One GM Core hazard in `hazards`, one Monster Core 2 hazard in its
    # bestiary beside a creature: each book reads only its own hazard.
    def hazard(name: str, book: str) -> dict:
        return {"name": name, "type": "hazard", "system": {
            "details": {"publication": {"title": book, "license": "ORC"}}}}
    pf2e = tmp_path / "packs" / "pf2e"
    for directory, doc in (("hazards", hazard("Pit", "Pathfinder GM Core")),
                           ("pathfinder-monster-core-2", hazard("Snare", "Pathfinder Monster Core 2"))):
        (pf2e / directory).mkdir(parents=True)
        (pf2e / directory / "doc.json").write_text(json.dumps(doc))
    cfg = conv.SYSTEMS["pf2e"]
    res = conv.Reserved(cfg["terms"])
    found = {book: [h["name"] for directory in conv.hazard_directories(cfg)
                    for h in conv.load(str(tmp_path), "pf2e", book, directory, res,
                                       doc_type="hazard")[0]]
             for book in ("Pathfinder GM Core", "Pathfinder Monster Core 2")}
    assert found == {"Pathfinder GM Core": ["Pit"], "Pathfinder Monster Core 2": ["Snare"]}


# Governing: SPEC-0014 REQ "Converter Configuration"
@pytest.mark.parametrize("cfg, directories", [
    ({"creature_directories": ["a", "b"]}, ["a", "b"]),
    ({"creature_directory": "alien-core-bestiary"}, ["alien-core-bestiary"]),
    ({}, [])])
def test_creature_directories_take_a_list_or_a_single_string(cfg, directories):
    assert conv.creature_directories(cfg) == directories


# Governing: SPEC-0014 REQ "Converter Configuration"
def test_starfinders_single_creature_directory_still_reads_as_one():
    assert conv.creature_directories(conv.SYSTEMS["sf2e"]) == ["alien-core-bestiary"]


# Governing: SPEC-0012 REQ "Converter Configuration Only",
#   SPEC-0012 REQ "Combined Build With Stable Ids"
def test_alien_core_feeds_the_gm_core_and_its_creatures_get_their_own_pack():
    assert list(conv.SYSTEMS["sf2e"]["books"].items()) == [
        ("Starfinder Player Core", "sf2e-player-core"),
        ("Starfinder Tech Core", "sf2e-tech-core"),
        ("Starfinder Galactic Ancestries", "sf2e-galactic-ancestries"),
        ("Starfinder Absalom Station", "sf2e-gm-core"),
        ("Starfinder Alien Core", "sf2e-gm-core")]
    # The creatures land in a pack appended after the ones the books feed, and
    # the bestiary that holds the npcs is the one that holds the hazards.
    assert conv.SYSTEMS["sf2e"]["creature_packs"] == {"Starfinder Alien Core": "sf2e-alien-core"}
    assert conv.SYSTEMS["sf2e"]["creature_directory"] == "alien-core-bestiary"
    assert conv.SYSTEMS["sf2e"]["hazard_directory"] == "alien-core-bestiary"


@pytest.mark.parametrize("name, tradition", [("Oracle", "Divine"), ("Champion", "Divine"),
                                             ("Sorcerer", ""), ("Witch", "")])
def test_player_core_2_class_traditions(name, tradition):
    assert conv.SYSTEMS["pf2e"]["traditions"][name] == tradition


def test_a_sorcerers_tradition_comes_from_the_bloodline_not_a_patron():
    assert spellcasting_line("Sorcerer") == (
        "Spellcasting: Trained in your bloodline's spell attack modifier and spell DC.")


def test_a_witch_still_reads_your_patrons():
    assert spellcasting_line("Witch") == (
        "Spellcasting: Trained in your patron's spell attack modifier and spell DC.")


def test_an_oracle_is_divine():
    assert spellcasting_line("Oracle") == "Spellcasting: Trained in divine spell attack modifier and spell DC."


def test_book_warns_that_its_ids_may_differ(tmp_path, capsys):
    # The book has no items in this empty checkout, so the run stops after warning.
    (tmp_path / "packs" / "pf2e").mkdir(parents=True)
    with pytest.raises(SystemExit):
        conv.run([str(tmp_path), "--book", "Pathfinder Player Core 2"])
    err = capsys.readouterr().err
    assert "warning: --book" in err and "do not commit" in err


def test_a_missing_book_fails_naming_it_and_writes_no_pack(tmp_path, monkeypatch, capsys):
    # Player Core has an item; Player Core 2 has none, as if Foundry renamed it.
    directory = tmp_path / "packs" / "pf2e" / "feats"
    directory.mkdir(parents=True)
    feat = foundry_feat("Plain Feat", "<p>You gain a +1 status bonus to Will saves.</p>")
    feat["system"]["publication"] = {"title": "Pathfinder Player Core", "license": "ORC"}
    (directory / "plain-feat.json").write_text(json.dumps(feat))
    write_pf2e_source(tmp_path)
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit) as stop:
        conv.run([str(tmp_path)])
    assert stop.value.code != 0
    assert '"Pathfinder Player Core 2"' in capsys.readouterr().err
    assert not (out / "content-packs").exists()


def write_pf2e_source(source: Path, en: dict | None = None) -> None:
    """What a `pf2e` run needs besides its books: the directories it must find,
    and the language files it reads `@Localize` text from."""
    for name in conv.SYSTEMS["pf2e"]["required_directories"] \
            + conv.creature_directories(conv.SYSTEMS["pf2e"]) \
            + conv.hazard_directories(conv.SYSTEMS["pf2e"]):
        (source / "packs" / "pf2e" / name).mkdir(parents=True, exist_ok=True)
    lang = source / "static" / "lang"
    lang.mkdir(parents=True, exist_ok=True)
    (lang / "en.json").write_text(json.dumps(en or {}))
    (lang / "re-en.json").write_text(json.dumps({}))


# --- language-file text ------------------------------------------------------------


# Governing: SPEC-0013 REQ "Foundry Pin Moves to 312d70f"
@pytest.fixture
def lang(monkeypatch):
    monkeypatch.setattr(conv, "LANG", [
        {"PF2E": {"Rule": {"PartOne": "You learn <strong>two</strong> spells.",
                           "Nested": "See @Localize[PF2E.Rule.PartOne]"}}},
        {"PF2E": {"Rule": {"PartOne": "the later file loses"}}},
    ])


def test_a_localize_key_reads_as_its_language_file_text(lang):
    assert conv.text("<p>@Localize[PF2E.Rule.PartOne]</p>") == "You learn two spells."


def test_a_localize_key_inside_language_text_is_read_too(lang):
    assert conv.text("<p>@Localize[PF2E.Rule.Nested]</p>") == "See You learn two spells."


def test_a_localize_label_wins_over_the_language_file(lang):
    assert conv.text("<p>@Localize[PF2E.Rule.PartOne]{Own words}</p>") == "Own words"


def test_a_localize_key_no_file_holds_reads_as_its_words(lang):
    assert conv.text("<p>@Localize[PF2E.Rule.SpellSwapping]</p>") == "Spell Swapping"


def test_without_language_files_a_key_reads_as_its_words(monkeypatch):
    monkeypatch.setattr(conv, "LANG", [])
    assert conv.text("<p>@Localize[PF2E.Rule.PartOne]</p>") == "Part One"


def test_missing_language_files_fail_naming_the_directory(tmp_path, monkeypatch, capsys):
    # Governing: SPEC-0014 REQ "Error Handling Standards" (creature directories too)
    for name in conv.SYSTEMS["pf2e"]["required_directories"] \
            + conv.creature_directories(conv.SYSTEMS["pf2e"]) \
            + conv.hazard_directories(conv.SYSTEMS["pf2e"]):
        (tmp_path / "packs" / "pf2e" / name).mkdir(parents=True, exist_ok=True)
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit) as stop:
        conv.run([str(tmp_path)])
    assert stop.value.code != 0
    assert "static/lang" in capsys.readouterr().err
    assert not (out / "content-packs").exists()


# Governing: SPEC-0013 REQ "Error Handling Standards"
def test_a_missing_equipment_directory_fails_naming_it(tmp_path, monkeypatch, capsys):
    write_pf2e_source(tmp_path)
    (tmp_path / "packs" / "pf2e" / "equipment").rmdir()
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit) as stop:
        conv.run([str(tmp_path)])
    assert stop.value.code != 0
    assert "packs/pf2e/equipment" in capsys.readouterr().err
    assert not (out / "content-packs").exists()


# Governing: SPEC-0014 REQ "Error Handling Standards"
def test_a_missing_creature_directory_fails_naming_it_and_writes_no_pack(
        tmp_path, monkeypatch, capsys):
    write_pf2e_source(tmp_path)
    (tmp_path / "packs" / "pf2e" / "pathfinder-monster-core").rmdir()
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit) as stop:
        conv.run([str(tmp_path)])
    assert stop.value.code != 0
    assert "packs/pf2e/pathfinder-monster-core" in capsys.readouterr().err
    assert not (out / "content-packs").exists()


# Governing: SPEC-0015 REQ "Error Handling Standards"
def test_a_missing_monster_core_2_directory_fails_naming_it_and_writes_no_pack(
        tmp_path, monkeypatch, capsys):
    # The directory holds both the book's creatures and its hazards.
    write_pf2e_source(tmp_path)
    (tmp_path / "packs" / "pf2e" / "pathfinder-monster-core-2").rmdir()
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit) as stop:
        conv.run([str(tmp_path)])
    assert stop.value.code != 0
    assert "packs/pf2e/pathfinder-monster-core-2" in capsys.readouterr().err
    assert not (out / "content-packs").exists()


# Governing: SPEC-0015 REQ "Error Handling Standards"
def test_monster_core_2_without_orc_items_fails_naming_it_and_writes_no_pack(
        tmp_path, monkeypatch, capsys):
    # Every earlier book has an item; Monster Core 2 has none.
    write_pf2e_source(tmp_path)
    directory = tmp_path / "packs" / "pf2e" / "feats"
    directory.mkdir(parents=True, exist_ok=True)
    for book in list(conv.SYSTEMS["pf2e"]["books"])[:-1]:
        feat = foundry_feat(f"{book} Feat", "<p>You gain a +1 status bonus to Will saves.</p>")
        feat["system"]["publication"] = {"title": book, "license": "ORC"}
        (directory / f"{conv.slug(book)}.json").write_text(json.dumps(feat))
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit) as stop:
        conv.run([str(tmp_path)])
    assert stop.value.code != 0
    assert '"Pathfinder Monster Core 2"' in capsys.readouterr().err
    assert not (out / "content-packs").exists()


# Governing: SPEC-0014 REQ "Error Handling Standards"
def test_monster_core_without_orc_items_fails_naming_it_and_writes_no_pack(
        tmp_path, monkeypatch, capsys):
    # Every earlier book has an item; Monster Core has none.
    write_pf2e_source(tmp_path)
    directory = tmp_path / "packs" / "pf2e" / "feats"
    directory.mkdir(parents=True, exist_ok=True)
    for book in ("Pathfinder Player Core", "Pathfinder Player Core 2", "Pathfinder GM Core"):
        feat = foundry_feat(f"{book} Feat", "<p>You gain a +1 status bonus to Will saves.</p>")
        feat["system"]["publication"] = {"title": book, "license": "ORC"}
        (directory / f"{conv.slug(book)}.json").write_text(json.dumps(feat))
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit) as stop:
        conv.run([str(tmp_path)])
    assert stop.value.code != 0
    assert '"Pathfinder Monster Core"' in capsys.readouterr().err
    assert not (out / "content-packs").exists()


# Governing: SPEC-0009 REQ "Rules Text Only Under Reserved Material" (own update to
#   pf2e-player-core: Foundry formulas said in words, issue 90)
def test_a_proficiency_ternary_gives_its_base_amount():
    out = conv.text("<p>takes @Damage[ternary(gte(@actor.system.skills.intimidation.rank,4),3,"
                    "ternary(gte(@actor.system.skills.intimidation.rank,3),2,1))d4[mental]] damage</p>")
    assert out == "takes 1d4 mental damage"


def test_a_damage_amount_with_no_type_is_said_in_words():
    assert conv.text("<p>takes @Damage[5*@item.level] damage</p>", "spell") == \
        "takes 5 x the spell's rank damage"


def test_a_damage_type_the_actor_chooses_is_left_to_its_rule():
    out = conv.text("<p>dealing @Damage[(@actor.level)d6[@actor.flags.system.barbarian.instinct"
                    ".dragon.damageType]|options:area-damage] damage</p>")
    assert out == "dealing (your level)d6 damage"


def test_an_inline_roll_names_the_ability_modifier():
    assert conv.text("<p>([[/r 10+(5*@actor.abilities.str.mod)]] feet)</p>") == \
        "(10 + (5 x your Strength modifier) feet)"


def test_a_plain_inline_roll_is_left_as_written():
    assert conv.text("<p>Roll [[/r 1d4+1]] on the table</p>") == "Roll 1d4+1 on the table"


# --- player gear ---------------------------------------------------------------------


def foundry_gear(name: str, book: str) -> dict:
    return {"name": name, "type": "equipment", "system": {
        "publication": {"title": book, "license": "ORC"},
        "description": {"value": "<p>You hold it.</p>"}, "level": {"value": 0},
        "price": {"value": {"gp": 1}}, "bulk": {"value": 1},
        "traits": {"value": [], "rarity": "common"}, "usage": {"value": "held-in-one-hand"}}}


# Player Core's gear used to be withheld while Grimoire's contract test held the
# pack to seven types; the sheet now declares `item`, so it ships with the ids it
# always claimed.
# Governing: SPEC-0013 REQ "Player Packs Gain Their Equipment",
#   SPEC-0016 REQ "Declared, Versioned and Indexed Together"
def test_player_core_gear_is_written_with_the_ids_it_claimed(tmp_path, monkeypatch):
    # Each bestiary needs an ORC item of its own, or the run stops naming it.
    # Governing: SPEC-0014 REQ "Error Handling Standards"
    for book, slug_ in (("Pathfinder Player Core", "pc"), ("Pathfinder Player Core 2", "pc2"),
                        ("Pathfinder Monster Core", "mc"), ("Pathfinder Monster Core 2", "mc2")):
        feats = tmp_path / "packs" / "pf2e" / "feats"
        feats.mkdir(parents=True, exist_ok=True)
        feat = foundry_feat(f"Feat {slug_}", "<p>You gain a +1 status bonus to Will saves.</p>")
        feat["system"]["publication"]["title"] = book
        (feats / f"feat-{slug_}.json").write_text(json.dumps(feat))
    gear = tmp_path / "packs" / "pf2e" / "equipment"
    gear.mkdir(parents=True)
    # The same name in both books: Player Core claims the plain id.
    (gear / "rope-pc.json").write_text(json.dumps(foundry_gear("Rope", "Pathfinder Player Core")))
    (gear / "rope-pc2.json").write_text(json.dumps(foundry_gear("Rope", "Pathfinder Player Core 2")))
    (gear / "lantern.json").write_text(json.dumps(foundry_gear("Lantern", "Pathfinder GM Core")))
    write_pf2e_source(tmp_path)
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    conv.run([str(tmp_path)])
    packs_dir = out / "content-packs"
    player_core = json.loads((packs_dir / "pf2e-player-core" / "item.json").read_text())
    assert [r["_id"] for r in player_core] == ["rope"]
    assert (packs_dir / "pf2e-player-core" / "feat.json").exists()
    rows = json.loads((packs_dir / "pf2e-player-core-2" / "item.json").read_text())
    assert [r["_id"] for r in rows] == ["rope-item"]


# --- hazard stats and item usage ----------------------------------------------------


def foundry_hazard_system(ac=10, hp_max=0, hardness=0, details="", saves=(0, 0, 0),
                          has_health=False) -> dict:
    fort, ref, will = saves
    return {
        "attributes": {"ac": {"value": ac}, "hardness": hardness, "hasHealth": has_health,
                       "hp": {"details": details, "max": hp_max, "value": hp_max}},
        "saves": {"fortitude": {"value": fort}, "reflex": {"value": ref},
                  "will": {"value": will}}}


# Governing: SPEC-0011 REQ "The hazard content type"
def test_a_hazard_without_hit_points_has_no_placeholder_stats():
    stats = conv.hazard_stats(foundry_hazard_system())
    assert stats == {"ac": "", "hp_details": "", "saves": ""}


# Governing: SPEC-0011 REQ "The hazard content type"
def test_a_hazard_without_hit_points_keeps_a_real_ac():
    assert conv.hazard_stats(foundry_hazard_system(ac=19))["ac"] == "19"


# Governing: SPEC-0011 REQ "The hazard content type"
def test_a_stale_has_health_flag_does_not_hide_real_stats():
    # Foundry works out hasHealth from hp.max when the actor loads.
    stats = conv.hazard_stats(foundry_hazard_system(ac=16, hp_max=24, hardness=5,
                                                    saves=(10, 4, 2), has_health=False))
    assert stats == {"ac": "16", "hp": 24, "hardness": 5, "hp_details": "",
                     "saves": "Fortitude 10, Reflex 4, Will 2"}


# Governing: SPEC-0011 REQ "The hazard content type"
def test_hit_points_are_decided_by_hp_max_alone():
    # hp.value is not a fallback: a hazard whose hp.max is 0 has no Hit Points.
    system = foundry_hazard_system(ac=16, hp_max=0, saves=(10, 4, 2))
    system["attributes"]["hp"]["value"] = 24
    stats = conv.hazard_stats(system)
    assert stats == {"ac": "16", "hp_details": "", "saves": ""}


# Governing: SPEC-0011 REQ "The hazard content type"
@pytest.mark.parametrize("hp_max", [None, "", "lots", "24", [], {}, True,
                                    float("inf"), float("nan"), -5])
def test_a_hp_max_that_is_not_a_number_counts_as_no_hit_points(hp_max):
    system = foundry_hazard_system(ac=16, saves=(10, 4, 2))
    system["attributes"]["hp"]["max"] = hp_max
    assert conv.hazard_stats(system) == {"ac": "16", "hp_details": "", "saves": ""}


# Governing: SPEC-0011 REQ "The hazard content type"
def test_hp_is_written_as_a_number_from_hp_max_when_hp_value_is_not_set():
    for value in (0, None, "", "24"):
        system = foundry_hazard_system(ac=16, hp_max=24)
        system["attributes"]["hp"]["value"] = value
        assert conv.hazard_stats(system)["hp"] == 24, value


# Governing: SPEC-0011 REQ "The hazard content type"
def test_a_null_save_is_left_out():
    stats = conv.hazard_stats(foundry_hazard_system(ac=22, hp_max=64, hardness=16,
                                                    saves=(24, 15, None)))
    assert stats["saves"] == "Fortitude 24, Reflex 15"


# Governing: SPEC-0011 REQ "The hazard content type"
def test_a_null_hardness_is_left_out_rather_than_written_null():
    stats = conv.hazard_stats(foundry_hazard_system(ac=18, hp_max=30, hardness=None))
    assert "hardness" not in stats
    assert stats["hp"] == 30


# Governing: SPEC-0011 REQ "The hazard content type"
def test_a_hazard_keeps_its_hp_details():
    stats = conv.hazard_stats(foundry_hazard_system(
        ac=27, hp_max=64, hardness=16, details="Joint Hardness: 16, Joint HP: 64 (BT 32)"))
    assert stats["hp_details"] == "Joint Hardness: 16, Joint HP: 64 (BT 32)"


# Governing: SPEC-0011 REQ "The hazard content type"
def test_the_gm_core_meta_declares_every_hazard_stat():
    meta = json.loads((REPO / "content-packs" / "sf2e-gm-core" / "_meta.json").read_text())
    fields = meta["content_types"]["hazard"]["fields"]
    for field in ("ac", "hp", "hardness", "hp_details", "saves"):
        assert field in fields, field


# Governing: SPEC-0011 REQ "The hazard content type"
def test_no_hazard_pack_carries_a_placeholder_stat():
    for pack in ("sf2e-gm-core", "pf2e-gm-core"):
        path = REPO / "content-packs" / pack / "hazard.json"
        if not path.exists():
            continue
        for row in json.loads(path.read_text()):
            assert "None" not in row["saves"], (pack, row["name"])
            assert row.get("hardness", 0) is not None, (pack, row["name"])
            if "hp" not in row:
                assert row["saves"] == "" and "hardness" not in row, (pack, row["name"])


# Governing: SPEC-0011 REQ "The item content type"
def test_an_abbreviated_usage_id_is_spelled_out():
    assert conv.usage_text("etched-onto-lm-nonmetal-armor") == \
        "Etched Onto Light or Medium Nonmetal Armor"
    assert conv.usage_text("etched-onto-med-heavy-armor") == "Etched Onto Medium or Heavy Armor"
    # Foundry's ids are backwards: the Holy rune has `wo-holy-rune` and needs a
    # weapon that is not unholy.
    assert conv.usage_text("etched-onto-weapon-wo-holy-rune") == \
        "Etched Onto a Weapon Without an Unholy Rune"
    assert conv.usage_text("etched-onto-weapon-wo-unholy-rune") == \
        "Etched Onto a Weapon Without a Holy Rune"
    assert conv.usage_text("held-in-one-plus-hands") == "Held in one or more Hands"
    assert conv.usage_text("held-in-one-hand") == "Held in one Hand"


# --- creation data, prerequisites, progressions, spells and items (SPEC-0016) ------
# Governing: SPEC-0016 REQ "Pack Enrichment for Creation Data",
#   SPEC-0016 REQ "Pack Enrichment for Feat Prerequisites",
#   SPEC-0016 REQ "Pack Enrichment for Class Progressions",
#   SPEC-0016 REQ "Pack Enrichment for Spell Lists",
#   SPEC-0016 REQ "Pack Enrichment for Item Properties",
#   SPEC-0016 REQ "Error Handling Standards", ADR-0009

PF2E_BOOK = "Pathfinder Player Core"
ALL_SIX = ["str", "dex", "con", "int", "wis", "cha"]


def pf2e_config() -> dict:
    return {**conv.SYSTEMS["pf2e"], "reserved": conv.Reserved(conv.SYSTEMS["pf2e"]["terms"])}


def foundry_entry(name: str, kind: str, system: dict, book: str = PF2E_BOOK) -> dict:
    return {"name": name, "type": kind, "system": {
        "publication": {"title": book, "license": "ORC"},
        "description": {"value": "<p>You gain a +1 status bonus to Will saves.</p>"},
        "traits": {"value": [], "rarity": "common"}, **system}}


def write_tree(root: Path, game: str, entries: dict[str, list[dict]]) -> Path:
    for directory, docs in entries.items():
        folder = root / "packs" / game / directory
        folder.mkdir(parents=True, exist_ok=True)
        for doc in docs:
            (folder / (conv.slug(doc["name"]) + ".json")).write_text(json.dumps(doc))
    return root


def foundry_class(name: str, spellcasting: int, key: list[str], class_feats: list[int],
                  items: dict | None = None) -> dict:
    return foundry_entry(name, "class", {
        "hp": 6, "keyAbility": {"value": key}, "perception": 1,
        "savingThrows": {"fortitude": 1, "reflex": 1, "will": 2},
        "trainedSkills": {"additional": 2, "value": ["arcana"]},
        "defenses": {"unarmored": 1, "light": 0, "medium": 0, "heavy": 0},
        "attacks": {"simple": 1, "martial": 0, "advanced": 0, "unarmed": 1,
                    "other": {"name": "", "rank": 0}},
        "spellcasting": spellcasting, "items": items or {}, "rules": [],
        "classFeatLevels": {"value": class_feats},
        "skillFeatLevels": {"value": [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]},
        "generalFeatLevels": {"value": [3, 7, 11, 15, 19]},
        "ancestryFeatLevels": {"value": [1, 5, 9, 13, 17]},
        "skillIncreaseLevels": {"value": [3, 5, 7, 9, 11, 13, 15, 17, 19]}})


def test_dwarf_boost_data():
    dwarf = {"boosts": {"0": {"value": ["con"]}, "1": {"value": ["wis"]}, "2": {"value": ALL_SIX}},
             "flaws": {"0": {"value": ["cha"]}}}
    assert conv.ancestry_boost_data(dwarf) == {
        "boost_list": ["constitution", "wisdom"], "free_boosts": 1, "flaw_list": ["charisma"]}


def test_a_restricted_ancestry_slot_counts_as_a_free_boost():
    # Urog: Constitution, Intelligence or Wisdom, and a free boost.
    urog = {"boosts": {"0": {"value": ["con"]}, "1": {"value": ["int", "wis"]},
                       "2": {"value": ALL_SIX}}, "flaws": {"0": {"value": ["cha"]}}}
    assert conv.ancestry_boost_data(urog)["boost_list"] == ["constitution"]
    assert conv.ancestry_boost_data(urog)["free_boosts"] == 2


@pytest.mark.parametrize("slots, choices, free", [
    ([["int", "wis"], ALL_SIX], ["intelligence", "wisdom"], 1),  # Acolyte
    ([ALL_SIX, ALL_SIX, ALL_SIX], [a.lower() for a in conv.ATTRIBUTES.values()], 2),  # Amnesiac
    ([["con", "dex", "str"], []], ["strength", "dexterity", "constitution"], 0),  # Feral Child
])
def test_background_boost_data(slots, choices, free):
    system = {"boosts": {str(i): {"value": v} for i, v in enumerate(slots)}}
    assert conv.background_boost_data(system) == {"boost_choices": choices, "free_boosts": free}


def test_the_dwarf_row_keeps_its_text_and_gains_its_lists(tmp_path):
    dwarf = foundry_entry("Dwarf", "ancestry", {
        "hp": 10, "size": "med", "speed": 20, "vision": "darkvision",
        "boosts": {"0": {"value": ["con"]}, "1": {"value": ["wis"]}, "2": {"value": ALL_SIX}},
        "flaws": {"0": {"value": ["cha"]}}, "languages": {"value": ["common"]}, "items": {}})
    write_tree(tmp_path, "pf2e", {"ancestries": [dwarf]})
    out, _ = conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {})
    row = out["ancestry"][0]
    assert row["boosts"] == "Constitution, Wisdom, Free" and row["flaws"] == "Charisma"
    assert (row["boost_list"], row["free_boosts"], row["flaw_list"]) == \
        (["constitution", "wisdom"], 1, ["charisma"])


def test_champion_is_not_a_caster_though_foundry_says_spellcasting(tmp_path):
    champion = foundry_class("Champion", 1, ["str", "dex"], [1, 2, 4])
    write_tree(tmp_path, "pf2e", {"classes": [champion]})
    out, _ = conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {})
    row = out["class"][0]
    assert row["caster"] == "none"
    assert row["key_options"] == ["strength", "dexterity"]
    assert all(r["max_rank"] == 0 for r in row["progression"])


def test_wizard_level_2_row(tmp_path):
    wizard = foundry_class("Wizard", 1, ["int"], [2, 4, 6], items={
        "a": {"level": 1, "name": "Arcane School", "uuid": "Compendium.pf2e.classfeatures.Item.Arcane School"},
        "b": {"level": 11, "name": "Gone Feature", "uuid": "Compendium.pf2e.classfeatures.Item.Gone Feature"}})
    feature = foundry_entry("Arcane School", "feat", {
        "level": {"value": 1}, "category": "classfeature",
        "traits": {"value": ["wizard"], "rarity": "common"}})
    write_tree(tmp_path, "pf2e", {"classes": [wizard], "class-features": [feature]})
    out, _ = conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {})
    row = out["class"][0]
    rows = row["progression"]
    assert [r["level"] for r in rows] == list(range(1, 21))
    assert rows[1]["class_feat"] and rows[1]["skill_feat"]
    assert not rows[1]["ancestry_feat"] and rows[1]["max_rank"] == 1
    assert rows[0]["feature_ids"] == row["feature_ids"] == "arcane-school"
    # A feature that was not built is not named.
    assert rows[10]["feature_names"] == ""
    assert [r["level"] for r in rows if r["ability_boosts"]] == [5, 10, 15, 20]
    assert rows[19]["max_rank"] == 10
    assert (row["simple_weapons"], row["martial_weapons"], row["advanced_weapons"],
            row["unarmed_attacks"]) == (2, 0, 0, 2)


def test_bounded_caster_rank_stops_at_9():
    assert conv.max_spell_rank(20, "bounded") == 9
    assert conv.max_spell_rank(20, "full") == 10
    assert conv.max_spell_rank(3, "full") == 2


def test_a_class_missing_from_the_caster_table_stops_the_build(tmp_path, capsys):
    write_tree(tmp_path, "pf2e", {"classes": [foundry_class("Kineticist", 0, ["con"], [1])]})
    with pytest.raises(SystemExit) as stopped:
        conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {})
    assert stopped.value.code == 1
    error = capsys.readouterr().err
    assert '"Kineticist"' in error and "caster" in error


def test_every_built_class_has_a_caster_entry():
    for game in ("pf2e", "sf2e"):
        for pack in conv.SYSTEMS[game]["books"].values():
            path = REPO / "content-packs" / pack / "class.json"
            if path.exists():
                for row in json.loads(path.read_text()):
                    assert row["caster"] == conv.SYSTEMS[game]["casters"][row["name"]]


SKILLS = conv.SYSTEMS["pf2e"]["skills"]


def test_skill_prerequisite_parsed():
    parsed, missed = conv.parse_prerequisites(["expert in Athletics"], 2, SKILLS, {})
    assert parsed["prereq_skills"] == [{"skill": "Athletics", "rank": 2}]
    assert missed == []


def test_unparsed_clause_kept_as_text_and_counted(tmp_path):
    claws = foundry_entry("Accursed Claws", "feat", {
        "level": {"value": 9}, "category": "ancestry", "actionType": {"value": "passive"},
        "actions": {"value": None}, "prerequisites": {"value": [{"value": "claw unarmed attack"}]}})
    write_tree(tmp_path, "pf2e", {"feats": [claws]})
    missed: list = []
    out, _ = conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {}, {}, missed)
    row = out["feat"][0]
    assert row["prerequisites"] == "claw unarmed attack"
    assert row["prereq_abilities"] == row["prereq_skills"] == row["prereq_feats"] == []
    assert row["prereq_level"] == 9
    assert missed == [("Accursed Claws", "claw unarmed attack")]


@pytest.mark.parametrize("clause, key, value", [
    ("Strength +2", "prereq_abilities", [{"ability": "strength", "min": 2}]),
    ("trained in Stealth and Survival", "prereq_skills",
     [{"skill": "Stealth", "rank": 1}, {"skill": "Survival", "rank": 1}]),
    ("trained in Society, and Thievery", "prereq_skills",
     [{"skill": "Society", "rank": 1}, {"skill": "Thievery", "rank": 1}]),
    ("legendary in Arcana", "prereq_skills", [{"skill": "Arcana", "rank": 4}]),
    ("Shield Block", "prereq_feats", [{"id": "shield-block"}]),
    ("Nimbus Ward and Solar Shield", "prereq_feats", [{"id": "nimbus-ward"}, {"id": "solar-shield"}]),
])
def test_a_clause_the_parser_knows(clause, key, value):
    feats = {"Shield Block": "shield-block", "Nimbus Ward": "nimbus-ward", "Solar Shield": "solar-shield"}
    parsed, missed = conv.parse_prerequisites([clause], 1, SKILLS, feats)
    assert parsed[key] == value and missed == []


@pytest.mark.parametrize("clause", [
    "trained in Arcana, Nature, Occultism, or Religion",  # an "or" is a choice
    "Intelligence +2 or Charisma +2",
    "master in Perception",  # not a skill
    "trained in Warfare Lore",
    "Wis +2 or ability to cast occult spells",
    "leaf order",  # a class feature, not a feat
    "shield block",  # a feat name only matches as written
    "Nimbus Ward and Glow",
])
def test_a_clause_the_parser_does_not_know_is_not_guessed(clause):
    parsed, missed = conv.parse_prerequisites([clause], 4, SKILLS, {"Shield Block": "shield-block",
                                                                   "Nimbus Ward": "nimbus-ward"})
    assert missed == [clause]
    assert parsed == {"prereq_level": 4, "prereq_abilities": [], "prereq_skills": [], "prereq_feats": []}


def test_a_level_clause_raises_the_prerequisite_level_only_upwards():
    assert conv.parse_prerequisites(["8th level"], 4, SKILLS, {})[0]["prereq_level"] == 8
    assert conv.parse_prerequisites(["2nd level"], 4, SKILLS, {})[0]["prereq_level"] == 4


def test_a_feat_named_by_an_earlier_book_resolves_to_its_id(tmp_path):
    later = foundry_entry("Follow Up", "feat", {
        "level": {"value": 2}, "category": "class", "actionType": {"value": "passive"},
        "actions": {"value": None}, "prerequisites": {"value": [{"value": "Earlier Feat"}]}},
        book="Pathfinder Player Core 2")
    write_tree(tmp_path, "pf2e", {"feats": [later]})
    out, _ = conv.build(str(tmp_path), "pf2e", "Pathfinder Player Core 2", pf2e_config(), {},
                        {"Earlier Feat": "earlier-feat"})
    assert out["feat"][0]["prereq_feats"] == [{"id": "earlier-feat"}]


@pytest.mark.parametrize("trait_values, kind", [
    (["focus", "wizard"], "focus"), (["cantrip", "fire"], "cantrip"),
    (["cantrip", "focus", "composition"], "focus"), (["fire"], "spell")])
def test_spell_kind(trait_values, kind):
    assert conv.spell_kind(trait_values) == kind


def test_focus_spell(tmp_path):
    spell = foundry_entry("Force Bolt", "spell", {
        "level": {"value": 1}, "time": {"value": "1"},
        "traits": {"value": ["focus", "force", "wizard"], "traditions": [], "rarity": "uncommon"}})
    cantrip = foundry_entry("Ignition", "spell", {
        "level": {"value": 1}, "time": {"value": "2"},
        "traits": {"value": ["cantrip", "fire"], "traditions": ["arcane", "primal"], "rarity": "common"}})
    write_tree(tmp_path, "pf2e", {"spells": [spell, cantrip]})
    out, _ = conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {})
    rows = {r["name"]: r for r in out["spell"]}
    assert rows["Force Bolt"]["kind"] == "focus"
    assert rows["Ignition"]["kind"] == "cantrip"
    assert rows["Ignition"]["tradition_list"] == ["Arcane", "Primal"]
    assert rows["Ignition"]["traditions"] == "Arcane, Primal"


FULL_PLATE = {"acBonus": 6, "dexCap": 0, "checkPenalty": -3, "speedPenalty": -10, "strength": 4,
              "category": "heavy", "group": "plate", "bulk": {"value": 4}, "level": {"value": 2},
              "price": {"value": {"gp": 30}}, "grade": None,
              "traits": {"value": ["bulwark"], "rarity": "common"}}


def test_full_plate(tmp_path):
    write_tree(tmp_path, "pf2e", {"equipment": [foundry_entry("Full Plate", "armor", FULL_PLATE)]})
    out, _ = conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {})
    row = out["item"][0]
    assert (row["ac_bonus"], row["dex_cap"], row["armor_category"], row["bulk_value"]) == (6, 0, "heavy", 4)
    assert (row["check_penalty"], row["speed_penalty"], row["strength_req"], row["armor_group"]) == \
        (-3, -10, 4, "plate")
    assert row["item_type"] == "armor" and row["invested_trait"] is False
    assert row["bulk"] == "4" and row["category"] == "Armor"
    # Pathfinder gear has no grade, and armour no weapon fields.
    assert "grade" not in row and "weapon_category" not in row


def test_armor_missing_a_required_field_stops_the_build_naming_both(tmp_path, capsys):
    broken = {k: v for k, v in FULL_PLATE.items() if k != "dexCap"}
    write_tree(tmp_path, "pf2e", {"equipment": [foundry_entry("Broken Plate", "armor", broken)]})
    with pytest.raises(SystemExit):
        conv.build(str(tmp_path), "pf2e", PF2E_BOOK, pf2e_config(), {})
    error = capsys.readouterr().err
    assert '"Broken Plate"' in error and "dexCap" in error


def test_sf2e_grade(tmp_path):
    stick = foundry_entry("Stun Stick (Ultimate)", "weapon", {
        "category": "simple", "group": "club", "grade": "ultimate", "bulk": {"value": 0.1},
        "damage": {"damageType": "bludgeoning", "dice": 1, "die": "d6"}, "level": {"value": 17},
        "traits": {"value": ["finesse", "invested"], "rarity": "common"}},
        book="Starfinder Player Core")
    write_tree(tmp_path, "sf2e", {"equipment": [stick]})
    out, _ = conv.build(str(tmp_path), "sf2e", "Starfinder Player Core", sf2e_config(), {})
    row = out["item"][0]
    assert row["grade"] == "ultimate"
    assert (row["weapon_category"], row["weapon_group"], row["damage"]) == ("simple", "club", "1d6 bludgeoning")
    assert row["bulk_value"] == 0.1 and row["invested_trait"] is True
    assert row["weapon_traits"] == "Finesse, Invested"


@pytest.mark.parametrize("damage, words", [
    ({"damageType": "piercing", "dice": 1, "die": ""}, "1 piercing"),
    ({"damageType": "acid", "dice": 1, "die": "",
      "persistent": {"faces": 6, "number": 1, "type": "acid"}}, "1 acid plus 1d6 persistent acid"),
    ({"damageType": "bludgeoning", "dice": 0, "die": ""}, ""),
])
def test_damage_text(damage, words):
    assert conv.damage_text(damage) == words


def test_the_pack_item_types_agree_with_the_sheets():
    for pack in sorted((REPO / "content-packs").glob("*2e-*/_meta.json")):
        meta = json.loads(pack.read_text())
        item = (meta.get("content_types") or {}).get("item")
        if not item:
            continue
        sheet = json.loads((REPO / "character-sheets" / meta["schema_id"]
                            / f"{meta['schema_id']}.json").read_text())
        assert item["fields"] == sheet["content_types"]["item"]["fields"], pack.parent.name


def test_the_run_summary_prints_the_unparsed_count(tmp_path, monkeypatch, capsys):
    for book, slug_ in (("Pathfinder Player Core", "pc"), ("Pathfinder Player Core 2", "pc2"),
                        ("Pathfinder GM Core", "gm"), ("Pathfinder Monster Core", "mc"),
                        ("Pathfinder Monster Core 2", "mc2")):
        feat = foundry_entry(f"Feat {slug_}", "feat", {
            "level": {"value": 1}, "category": "general", "actionType": {"value": "passive"},
            "actions": {"value": None},
            "prerequisites": {"value": [{"value": "claw unarmed attack"}]}}, book=book)
        write_tree(tmp_path, "pf2e", {"feats": [feat]})
    write_pf2e_source(tmp_path)
    monkeypatch.setattr(conv, "ROOT", tmp_path / "repo")
    conv.run([str(tmp_path)])
    printed = capsys.readouterr().out
    assert "pf2e-player-core unparsed prerequisite clauses: 1" in printed
    assert printed.splitlines()[-1] == "unparsed prerequisite clauses: 5"


# --- the source is public foundryvtt/pf2e ---------------------------------------------
# Governing: SPEC-0013 REQ "Foundry Pin Moves to 312d70f"

PUBLIC = "https://github.com/foundryvtt/pf2e.git"
FEAT = "packs/pf2e/feats/toughness.json"


def git_repo(path: Path, origin: str = PUBLIC, fetched: bool = True) -> Path:
    """A one-commit checkout; `fetched` puts its commit on a branch of origin."""
    def git(*args: str) -> None:
        subprocess.run(["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@t",
                        "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)
    for name in (FEAT, "static/lang/en.json"):
        (path / name).parent.mkdir(parents=True, exist_ok=True)
        (path / name).write_text("{}")
    (path / ".gitignore").write_text("ignored.json\n")
    git("init", "-q")
    git("add", "-A")
    git("commit", "-q", "-m", "x")
    git("remote", "add", "origin", origin)
    if fetched:
        git("update-ref", "refs/remotes/origin/v14-dev", "HEAD")
    return path


def refusal(source: Path, capsys) -> str:
    with pytest.raises(SystemExit):
        check_source(str(source))
    return capsys.readouterr().err


def test_a_clean_public_checkout_is_accepted(tmp_path):
    repo = git_repo(tmp_path / "pf2e")
    (repo / "notes.txt").write_text("not read by the converter")
    assert re.fullmatch(r"[0-9a-f]{40}", check_source(str(repo)))


def test_a_source_that_is_not_a_git_checkout_stops_the_run(tmp_path, capsys):
    assert "not a git checkout" in refusal(tmp_path, capsys)


def test_a_fork_of_foundry_stops_the_run(tmp_path, capsys):
    repo = git_repo(tmp_path / "pf2e", "ssh://git@git.example.com:2222/me/foundry-pf2e.git")
    assert "not https://github.com/foundryvtt/pf2e" in refusal(repo, capsys)


def test_a_commit_only_in_the_local_checkout_stops_the_run(tmp_path, capsys):
    repo = git_repo(tmp_path / "pf2e", fetched=False)
    assert "is not on any branch of foundryvtt/pf2e" in refusal(repo, capsys)


@pytest.mark.parametrize("name", [FEAT, "static/lang/en.json", "packs/pf2e/feats/new.json",
                                  "packs/pf2e/feats/ignored.json"])
def test_a_file_that_differs_from_the_commit_stops_the_run(tmp_path, capsys, name):
    repo = git_repo(tmp_path / "pf2e")
    (repo / name).write_text('{"name": "Edited"}')
    error = refusal(repo, capsys)
    assert "1 file(s) differ" in error and name in error


def test_a_deleted_file_stops_the_run(tmp_path, capsys):
    repo = git_repo(tmp_path / "pf2e")
    (repo / FEAT).unlink()
    assert FEAT in refusal(repo, capsys)


def test_a_machine_without_git_gets_an_error_not_a_traceback(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))
    assert "git: not found" in refusal(tmp_path, capsys)


def test_a_run_checks_its_source_before_writing(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(conv, "check_source", check_source)
    out = tmp_path / "repo"
    monkeypatch.setattr(conv, "ROOT", out)
    with pytest.raises(SystemExit):
        conv.run([str(git_repo(tmp_path / "pf2e", fetched=False))])
    assert "is not on any branch" in capsys.readouterr().err
    assert not out.exists()


@pytest.mark.parametrize("url, public", [
    (PUBLIC, True),
    ("https://github.com/foundryvtt/pf2e", True),
    ("https://github.com/FoundryVTT/pf2e.git", True),
    ("git@github.com:foundryvtt/pf2e.git", True),
    ("ssh://git@github.com/foundryvtt/pf2e.git", True),
    ("https://notgithub.com/foundryvtt/pf2e", False),
    ("https://example.com/github.com/foundryvtt/pf2e", False),
    ("https://github.com/foundryvtt/pf2e-extra", False),
    ("https://github.com/me/pf2e.git", False),
])
def test_only_the_public_repository_is_recognised(url, public):
    assert bool(conv.PUBLIC_REPO.search(url)) is public


# Governing: SPEC-0016 REQ "Pack Enrichment for Item Properties"
def test_player_core_ships_full_plate():
    rows = json.loads((REPO / "content-packs" / "pf2e-player-core" / "item.json").read_text())
    plate = next(r for r in rows if r["name"] == "Full Plate")
    assert (plate["ac_bonus"], plate["dex_cap"], plate["armor_category"], plate["bulk_value"]) == \
        (6, 0, "heavy", 4)
