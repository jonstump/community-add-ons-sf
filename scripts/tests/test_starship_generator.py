"""Tests for scripts/starfinder-2e-starship/generate.py and the sheet it fills.

Grimoire's contract tests (the grimoire-contract job) prove the sheet installs
and every formula parses. These check what that job does not: the committed
sheet matches the generator, and each formula gives the table's number for
every frame at every level, and each station row's grade is the right one
for its type and level. The generated formulas use only `name == '...'` or
`name == "..."` (joined by `or`), `level <= N`, ternaries, whole numbers and
quoted text, so a small evaluator here reads them without needing Grimoire.
"""
# Governing: SPEC-0004 REQ "Generated Frame Formulas", REQ "Frame Statistics", REQ "Ship Identity",
#   REQ "Armor Class", REQ "Saving Throws", REQ "Hull, Shields and Damage State",
#   REQ "Battle Stations", REQ "Expansion Bays"
import importlib.util
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SHEET = REPO / "character-sheets" / "starfinder-2e-starship" / "starfinder-2e-starship.json"

_spec = importlib.util.spec_from_file_location(
    "starship_generate", REPO / "scripts" / "starfinder-2e-starship" / "generate.py")
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)

_TOKEN = re.compile(r"""\s*('[^']*'|"[^"]*"|\d+|==|<=|[?:()]|[a-z_]+)""")


def _tokens(formula):
    out, pos = [], 0
    while pos < len(formula):
        match = _TOKEN.match(formula, pos)
        assert match, f"unexpected text at {formula[pos:pos + 20]!r}"
        out.append(match.group(1))
        pos = match.end()
    return out


def evaluate(formula, context):
    """Evaluate the generated subset; returns (value, nesting depth)."""
    tokens = _tokens(formula)

    def atom(i):
        tok = tokens[i]
        if tok == "(":
            value, depth, i = expr(i + 1)
            assert tokens[i] == ")"
            return value, depth, i + 1
        if tok[0] in "'\"":
            return tok[1:-1], 1, i + 1
        if tok.isdigit():
            return int(tok), 1, i + 1
        raise AssertionError(f"unexpected token {tok!r}")

    def compare(i):
        name, op, literal = tokens[i], tokens[i + 1], tokens[i + 2]
        literal = literal[1:-1] if literal[0] in "'\"" else int(literal)
        return (context[name] == literal if op == "==" else context[name] <= literal), i + 3

    def expr(i):
        if re.fullmatch(r"[a-z_]+", tokens[i]) and tokens[i + 1] in ("==", "<="):
            test, i = compare(i)
            while tokens[i] == "or":
                other, i = compare(i + 1)
                test = test or other
            assert tokens[i] == "?"
            yes, yes_depth, i = expr(i + 1)
            assert tokens[i] == ":"
            no, no_depth, i = expr(i + 1)
            return (yes if test else no), 1 + max(yes_depth, no_depth), i
        return atom(i)

    value, depth, end = expr(0)
    assert end == len(tokens)
    return value, depth


@pytest.fixture(scope="module")
def fields():
    return json.loads(SHEET.read_text(encoding="utf-8"))["fields"]


def stat(fields, field, frame, level):
    return evaluate(fields[field]["default_from"], {"frame": frame, "level": level})[0]


def test_sheet_matches_generator():
    assert gen.render() == SHEET.read_text(encoding="utf-8"), \
        "run python3 scripts/starfinder-2e-starship/generate.py"


def test_tables_are_complete():
    assert set(gen.FRAMES) == {"Bulwark", "Explorer", "Skirmisher"}
    for frame, rows in gen.FRAMES.items():
        assert len(rows) == 20, frame
        assert all(len(row) == 7 and all(isinstance(n, int) for n in row) for row in rows), frame


@pytest.mark.parametrize("frame", ["Bulwark", "Explorer", "Skirmisher"])
def test_every_level_matches_the_table(fields, frame):
    for level, row in enumerate(gen.FRAMES[frame], start=1):
        for field, column in gen.TABLE_FIELDS.items():
            assert stat(fields, field, frame, level) == row[column], (frame, level, field)
        assert stat(fields, "sensor_range", frame, level) == gen.SENSOR_RANGE[frame]
        assert stat(fields, "bay_slots", frame, level) == 4


def _ship(fields, frame, level):
    keys = ("hull_max", "shields_max", "frame_ac", "fortitude_base", "reflex_base", "will_base", "speed")
    return tuple(stat(fields, key, frame, level) for key in keys)


def test_bulwark_at_level_5(fields):
    # SPEC-0004 REQ "Frame Statistics" scenario "Bulwark at level 5"
    assert _ship(fields, "Bulwark", 5) == (92, 31, 21, 14, 13, 13, 2)


def test_level_up(fields):
    # SPEC-0004 REQ "Frame Statistics" scenario "Level up"
    assert _ship(fields, "Bulwark", 6)[:6] == (108, 36, 22, 15, 14, 14)


def test_explorer_at_level_1_as_the_books_example(fields):
    # SPEC-0004 REQ "Frame Statistics" scenario "Explorer at level 1, as the book's example"
    assert _ship(fields, "Explorer", 1) == (24, 11, 15, 8, 6, 9, 3)
    assert stat(fields, "bay_slots", "Explorer", 1) == 4


def test_explorer_reflex_at_level_8(fields):
    # SPEC-0004 REQ "Saving Throws" scenario "Reflex in cover" starts from this base
    assert stat(fields, "reflex_base", "Explorer", 8) == 16


@pytest.mark.parametrize("field", sorted(gen.TABLE_FIELDS) + ["sensor_range", "bay_slots"])
def test_frame_other_fills_nothing(fields, field):
    # SPEC-0004 REQ "Ship Identity" scenario "New ship"
    assert stat(fields, field, "Other", 5) == ""


def test_formulas_within_grimoire_limits(fields):
    for field in list(gen.TABLE_FIELDS) + ["sensor_range", "bay_slots"] + list(gen.HELMED):
        formula = fields[field]["default_from"]
        assert len(formula) <= 20_000, field
        assert evaluate(formula, {"frame": "Bulwark", "level": 1})[1] <= 64, field
    formula = _grade_formula(fields)
    assert len(formula) <= 20_000
    assert evaluate(formula, {"station": "Other", "level": 1})[1] <= 64


def helmed(fields, field, level):
    return evaluate(fields[field]["default_from"], {"level": level})[0]


@pytest.mark.parametrize("level, ac, reflex", [
    (1, 0, 0), (4, 0, 0), (5, 1, 0), (7, 1, 0), (8, 1, 1), (10, 1, 1), (11, 2, 1),
    (13, 2, 1), (14, 2, 2), (17, 2, 2), (18, 3, 3), (20, 3, 3)])
def test_helmed_bonuses_follow_level(fields, level, ac, reflex):
    # SPEC-0004 REQ "Armor Class" (+1 at 5, +2 at 11, +3 at 18) and
    # REQ "Saving Throws" (+1 at 8, +2 at 14, +3 at 18)
    assert helmed(fields, "helmed_ac", level) == ac
    assert helmed(fields, "helmed_reflex", level) == reflex


def _grade_formula(fields):
    (column,) = [c for c in fields["stations"]["columns"] if c["key"] == "grade"]
    return column["default_from"]


def grade(fields, station, level):
    return evaluate(_grade_formula(fields), {"station": station, "level": level})[0]


WEAPONS = [1, 2, 4, 10, 12, 16, 19]
SYSTEMS = [1, 2, 5, 8, 11, 14, 18]


@pytest.mark.parametrize("station, starts", [
    ("Gunnery", WEAPONS), ("Drone Console", WEAPONS), ("Pilot's Console", SYSTEMS),
    ("Generator", SYSTEMS), ("Scanners", SYSTEMS), ("Magic Conduit", SYSTEMS)])
def test_station_grade_at_every_level(fields, station, starts):
    # SPEC-0004 REQ "Battle Stations": the Weapons and Systems tracks
    for level in range(1, 21):
        want = gen.GRADES[sum(1 for start in starts if start <= level) - 1]
        assert grade(fields, station, level) == want, (station, level)


def test_station_grade_scenarios(fields):
    # SPEC-0004 REQ "Battle Stations" scenarios "The book's example stations"
    # and "Station grade follows level"
    for station in ("Pilot's Console", "Generator", "Gunnery", "Magic Conduit", "Scanners"):
        assert grade(fields, station, 1) == "Commercial"
    assert (grade(fields, "Gunnery", 10), grade(fields, "Pilot's Console", 10)) == ("Superior", "Superior")
    assert (grade(fields, "Gunnery", 11), grade(fields, "Pilot's Console", 11)) == ("Superior", "Elite")
    assert grade(fields, "Other", 11) == ""


def test_station_and_bay_lists(fields):
    # SPEC-0004 REQ "Battle Stations" and REQ "Expansion Bays"
    columns = {c["key"]: c for c in fields["stations"]["columns"]}
    assert list(columns) == ["p", "station", "name", "is_default", "grade", "upgrades",
                             "default_upgrade", "damage", "range", "weapon_traits"]
    assert columns["station"]["options"] == [
        "Pilot's Console", "Gunnery", "Generator", "Scanners", "Drone Console", "Magic Conduit", "Other"]
    assert set(columns["station"]["options"]) == set(gen.STATION_TRACK) | {"Other"}
    assert columns["grade"]["options"] == gen.GRADES
    assert columns["is_default"]["type"] == "checkbox"
    assert "max_rows" not in fields["stations"]
    bays = {c["key"]: c["type"] for c in fields["bays"]["columns"]}
    assert bays == {"name": "text", "notes": "text", "free": "checkbox"}


def test_defenses_and_damage_state():
    # SPEC-0004 REQ "Armor Class", "Saving Throws", "Hull, Shields and Damage State",
    # "Expansion Bays". Grimoire's evaluator runs the scenarios; this pins the formulas.
    sheet = json.loads(SHEET.read_text(encoding="utf-8"))
    fields, computed = sheet["fields"], sheet["computed"]
    assert "default" not in fields["piloting_dc"] and "default_from" not in fields["piloting_dc"]
    assert [o["value"] for o in fields["evade"]["options"]] == [0, 1, 2]
    assert fields["evade"]["default"] == 0
    assert fields["in_cover"]["type"] == "checkbox"
    assert fields["cover_bonus"]["default"] == 4
    assert fields["helmed_fortitude"]["default"] == 0 and fields["helmed_will"]["default"] == 0
    assert (fields["compromised"]["min"], fields["compromised"]["max"]) == (0, 10)
    assert fields["wrecked"]["min"] == 0 and "max" not in fields["wrecked"]
    assert computed["armor_class"]["formula"] == \
        "max(frame_ac, piloting_dc) + helmed_ac + max(evade, in_cover ? cover_bonus : 0)"
    assert computed["fortitude"]["formula"] == "signed(fortitude_base + helmed_fortitude)"
    assert computed["reflex"]["formula"] == \
        "signed(reflex_base + helmed_reflex + (in_cover ? cover_bonus : 0))"
    assert computed["will"]["formula"] == "signed(will_base + helmed_will)"
    assert computed["recovery_dc"]["formula"] == "compromised > 0 ? 10 + compromised : ''"
    assert computed["bay_slots_used"]["formula"] == "len(bays) - count_where(bays, 'free', true)"
    rules = {v["rule"] for v in sheet["validators"]}
    assert rules == {"compromised < 10", "bay_slots_used <= bay_slots"}


def test_identity_and_defaults():
    sheet = json.loads(SHEET.read_text(encoding="utf-8"))
    assert sheet["id"] == "starfinder-2e-starship"
    assert sheet["system"] == "Starfinder 2e"
    assert sheet["author"] == "jonstump"
    assert sheet["license"] == "ORC"
    assert sheet["name_field"] == "ship_name"
    assert "content_types" not in sheet
    fields = sheet["fields"]
    assert fields["frame"]["default"] == "Other"
    assert fields["frame"]["options"] == ["Bulwark", "Explorer", "Skirmisher", "Other"]
    assert (fields["level"]["min"], fields["level"]["max"]) == (1, 20)
    assert fields["traits"]["default"] == "Medium, Tech"
    assert "vitality" in fields["immunities"]["default"]
    assert fields["hull_current"]["default_from"] == "hull_max"
    assert fields["shields_current"]["default_from"] == "shields_max"
