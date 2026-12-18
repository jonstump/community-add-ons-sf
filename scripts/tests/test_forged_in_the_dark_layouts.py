"""Tests for the forged-in-the-dark sheet's desktop and phone layouts, identity
and README.

Grimoire's contract tests (the grimoire-contract job) prove the sheet installs
with its layouts, and test_forged_in_the_dark_sheet.py checks its formulas.
These check what neither does:

- the desktop's three tabs, and that each phone tab title is one word;
- each action is four pips and stress nine, in both layouts, and every pip
  track has a label;
- the phone layout places every field and computed value the desktop does;
- both layouts show the SRD's two generic xp triggers as fixed text;
- the sheet's name and system leave out the Blades name, its attribution is
  One Seven Design's text word for word, and the README records where and
  when that text was copied, and what the SRD leaves out.
"""
# Governing: SPEC-0008 REQ "Layouts", REQ "Sheet Identity and Naming",
#   REQ "Licence Attribution", REQ "Coin, Stash and XP", "Accessibility Requirements",
#   SPEC-0001 REQ "Phone Layout"
import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
FOLDER = REPO / "character-sheets" / "forged-in-the-dark"
SHEET = json.loads((FOLDER / "forged-in-the-dark.json").read_text(encoding="utf-8"))
# The README wraps its lines; read it as running text.
README = re.sub(r"\s+", " ", (FOLDER / "README.md").read_text(encoding="utf-8"))
DESKTOP = "forged-in-the-dark.html"
PHONE = "forged-in-the-dark.mobile.html"
LAYOUTS = (DESKTOP, PHONE)

# One Seven Design's required credit, from https://bladesinthedark.com/node/33.
ATTRIBUTION = (
    "This work is based on Blades in the Dark (found at http://www.bladesinthedark.com/), "
    "product of One Seven Design, developed and authored by John Harper, and licensed for "
    "our use under the Creative Commons Attribution 3.0 Unported license "
    "(http://creativecommons.org/licenses/by/3.0/)."
)
# The SRD's two generic end-of-session xp triggers, from the "Experience"
# section of Blades-in-the-Dark-SRD.md; the playbook's own is a field.
GENERIC_XP_TRIGGERS = (
    "You expressed your beliefs, drives, heritage, or background",
    "You struggled with issues from your vice or traumas",
)
ACTIONS = (
    "hunt", "study", "survey", "tinker",
    "finesse", "prowl", "skirmish", "wreck",
    "attune", "command", "consort", "sway",
)

# Attributes that name a field or computed value, by directive.
NAMES = {
    "g-field": ("name",),
    "g-computed": ("name",),
    "g-value": ("name",),
    "g-label": ("name",),
    "g-option": ("field",),
    "g-pips": ("value",),
    "g-repeat": ("over",),
}


class Directives(HTMLParser):
    """Every directive's attributes, the tab titles, and the names placed
    outside a g-repeat (inside one, a name is that row's column)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pips, self.tabs, self.names = [], [], set()
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "g-tab":
            self.tabs.append(attrs.get("title", ""))
        if tag == "g-pips":
            self.pips.append(attrs)
        if self.depth == 0 or tag == "g-repeat":
            for attr in NAMES.get(tag, ()):
                if attrs.get(attr):
                    self.names.add(attrs[attr])
        if tag == "g-repeat":
            self.depth += 1

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag == "g-repeat":
            self.depth -= 1

    def handle_endtag(self, tag):
        if tag == "g-repeat":
            self.depth -= 1


def parse(name):
    parser = Directives()
    parser.feed((FOLDER / name).read_text(encoding="utf-8"))
    return parser


def test_the_desktop_has_the_three_pages():
    assert parse(DESKTOP).tabs == ["Character", "Abilities & XP", "Gear & Notes"]


def test_every_phone_tab_title_is_one_word():
    tabs = parse(PHONE).tabs
    assert tabs, "the phone layout has no tabs"
    assert all(title and " " not in title and title.isalpha() for title in tabs), tabs


@pytest.mark.parametrize("layout", LAYOUTS)
def test_each_action_is_four_pips_and_stress_nine(layout):
    counts = {p["value"]: p.get("count") for p in parse(layout).pips}
    assert {a: counts.get(a) for a in ACTIONS} == {a: "4" for a in ACTIONS}
    assert counts.get("stress") == "9"


@pytest.mark.parametrize("layout", LAYOUTS)
def test_every_pip_track_has_a_label(layout):
    unlabelled = [p for p in parse(layout).pips if not (p.get("label") or "").strip()]
    assert not unlabelled


@pytest.mark.parametrize("layout", LAYOUTS)
def test_every_pip_track_reads_a_number_field(layout):
    fields = SHEET["fields"]
    for pip in parse(layout).pips:
        assert fields.get(pip["value"], {}).get("type") == "number", pip


@pytest.mark.parametrize("layout", LAYOUTS)
def test_both_generic_xp_triggers_are_fixed_text(layout):
    text = re.sub(r"\s+", " ", (FOLDER / layout).read_text(encoding="utf-8"))
    for trigger in GENERIC_XP_TRIGGERS:
        assert trigger in text, trigger


def test_the_phone_places_every_value_the_desktop_does():
    desktop, phone = parse(DESKTOP).names, parse(PHONE).names
    declared = set(SHEET["fields"]) | set(SHEET["computed"])
    assert desktop <= declared, desktop - declared
    assert not desktop - phone, f"only on the desktop: {sorted(desktop - phone)}"


def test_the_desktop_places_every_field_and_computed_value():
    declared = set(SHEET["fields"]) | set(SHEET["computed"])
    missing = declared - parse(DESKTOP).names
    assert not missing, f"reachable only through All values: {sorted(missing)}"


def test_the_title_leaves_out_the_blades_name():
    assert SHEET["id"] == "forged-in-the-dark"
    assert SHEET["system"] == "Forged in the Dark"
    for key in ("name", "system"):
        assert "blades in the dark" not in SHEET[key].lower()


def test_the_licence_is_cc_by_3():
    assert SHEET["license"] == "CC-BY-3.0"
    assert SHEET["license_url"] == "https://creativecommons.org/licenses/by/3.0/"


def test_the_attribution_is_one_seven_designs_text_word_for_word():
    assert SHEET["attribution"] == ATTRIBUTION


def test_the_readme_records_the_credit_its_source_and_the_date():
    assert ATTRIBUTION in README
    assert "https://bladesinthedark.com/node/33" in README
    assert "2026-12-13" in README


def test_the_readme_records_what_the_srd_leaves_out():
    for excluded in ("Duskwall", "NPCs", "artwork", "maps", "core book"):
        assert excluded in README, excluded
    assert "does not endorse" in README


def test_the_sheet_ships_both_layouts_and_both_stylesheets():
    for name in (DESKTOP, PHONE, "forged-in-the-dark.css", "forged-in-the-dark.mobile.css"):
        assert (FOLDER / name).is_file(), name
