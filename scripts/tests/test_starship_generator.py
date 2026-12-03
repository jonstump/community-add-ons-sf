"""Tests for scripts/starfinder-2e-starship/generate.py and the sheet it fills.

Grimoire's contract tests (the grimoire-contract job) prove the sheet installs
and every formula parses. These check what that job does not: the committed
sheet matches the generator, and each formula gives the table's number for
every frame at every level. The formulas use only `frame == '...'`,
`level <= N`, ternaries, whole numbers and '', so a small evaluator here reads
them without needing Grimoire.
"""
# Governing: SPEC-0004 REQ "Generated Frame Formulas", REQ "Frame Statistics", REQ "Ship Identity"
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

_TOKEN = re.compile(r"\s*(''|'[^']*'|\d+|==|<=|[?:()]|[a-z_]+)")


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
        if tok == "''":
            return "", 1, i + 1
        if tok.isdigit():
            return int(tok), 1, i + 1
        raise AssertionError(f"unexpected token {tok!r}")

    def expr(i):
        if re.fullmatch(r"[a-z_]+", tokens[i]) and tokens[i + 1] in ("==", "<="):
            name, op, literal = tokens[i], tokens[i + 1], tokens[i + 2]
            literal = literal.strip("'") if literal.startswith("'") else int(literal)
            test = context[name] == literal if op == "==" else context[name] <= literal
            assert tokens[i + 3] == "?"
            yes, yes_depth, i = expr(i + 4)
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
    for field in list(gen.TABLE_FIELDS) + ["sensor_range", "bay_slots"]:
        formula = fields[field]["default_from"]
        assert len(formula) <= 20_000, field
        assert evaluate(formula, {"frame": "Bulwark", "level": 1})[1] <= 64, field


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
