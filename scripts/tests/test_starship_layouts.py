"""Tests for the starfinder-2e-starship sheet's desktop and phone layouts.

Grimoire's contract tests (the grimoire-contract job) prove the sheet installs
with its layouts and computes an empty ship, and test_check_sheet_layouts.py
proves every name a layout draws exists and the phone reaches every desktop
value. These check what neither does:

- the tabs, and that each phone tab title is one word;
- on a phone each battle station is a card, with its default upgrade only on a
  default station and its weapon on a gunnery station;
- on the desktop the default upgrade is shown only for default stations;
- the cells the stylesheets hide in the list editors are the columns the
  layouts draw elsewhere, so a reordered column cannot hide the wrong value;
- the Helmed bonuses, Evade and cover sit beside the values they change;
- the phone stylesheet stands alone, and the README carries the sheet's credit.

The layouts' `<g-if>` tests use only `row.name`, `row.name == '...'` and `or`,
so a small evaluator here reads them without needing Grimoire.
"""
# Governing: SPEC-0004 REQ "Layouts", REQ "Sheet Identity", REQ "Battle Stations",
#   SPEC-0001 REQ "Phone Layout"
import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
FOLDER = REPO / "character-sheets" / "starfinder-2e-starship"
SHEET = json.loads((FOLDER / "starfinder-2e-starship.json").read_text(encoding="utf-8"))
DESKTOP = "starfinder-2e-starship.html"
PHONE = "starfinder-2e-starship.mobile.html"


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()

    def ancestors(self):
        node = self.parent
        while node is not None:
            yield node
            node = node.parent

    def classes(self):
        return (self.attrs.get("class") or "").split()


class Tree(HTMLParser):
    VOID = {"br", "hr", "img"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", {}, None)
        self.at = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.at)
        self.at.children.append(node)
        if tag not in self.VOID:
            self.at = node

    def handle_startendtag(self, tag, attrs):
        self.at.children.append(Node(tag, attrs, self.at))

    def handle_endtag(self, tag):
        node = self.at
        while node is not self.root and node.tag != tag:
            node = node.parent
        assert node is not self.root, f"stray </{tag}>"
        self.at = node.parent


def parse(name):
    tree = Tree()
    tree.feed((FOLDER / name).read_text(encoding="utf-8"))
    tree.close()
    assert tree.at is tree.root, f"{name}: unclosed <{tree.at.tag}>"
    return tree.root


@pytest.fixture(scope="module", params=[DESKTOP, PHONE])
def layout(request):
    return parse(request.param)


def fields_named(root, name):
    return [n for n in root.walk() if n.tag == "g-field" and n.attrs.get("name") == name]


def enclosing(node, tag):
    return next((a for a in node.ancestors() if a.tag == tag), None)


def conditions(node):
    """The tests of every <g-if> around a node, innermost first."""
    return [a.attrs["test"] for a in node.ancestors() if a.tag == "g-if"]


_TERM = re.compile(r"^row\.([a-z_]+)(?: == '([^']*)')?$")


def holds(test, row):
    """Work out a row condition: `row.x` or `row.x == '...'` terms joined by `or`."""
    result = False
    for term in test.split(" or "):
        match = _TERM.match(term.strip())
        assert match, f"unexpected condition {test!r}: extend this evaluator"
        key, expected = match.groups()
        assert key in COLUMNS, f"{test!r} reads {key!r}, which is not a station column"
        value = row.get(key, "")
        result = result or (value == expected if expected is not None else bool(value))
    return result


COLUMNS = [c["key"] for c in SHEET["fields"]["stations"]["columns"]]


def station(kind, **cells):
    row = {key: "" for key in COLUMNS}
    row.update(is_default=False, station=kind)
    row.update(cells)
    return row


def tabs(root):
    return [n.attrs.get("title") for n in root.walk() if n.tag == "g-tab"]


# --- tabs -----------------------------------------------------------------------

def test_desktop_tabs():
    assert tabs(parse(DESKTOP)) == ["Ship", "Stations", "Bays"]


def test_phone_tabs_are_one_word_each():
    titles = tabs(parse(PHONE))
    assert titles == ["Combat", "Stations", "Bays", "Ship"]
    assert all(re.fullmatch(r"[A-Za-z]+", t) for t in titles)


# --- battle stations ------------------------------------------------------------

def phone_cards():
    root = parse(PHONE)
    repeats = [n for n in root.walk() if n.tag == "g-repeat" and n.attrs.get("over") == "stations"]
    assert len(repeats) == 1, "the phone layout draws the stations once, as cards"
    cards = [n for n in repeats[0].children if "card" in n.classes()]
    assert len(cards) == 1, "each pass of the stations repeat draws one card"
    return cards[0]


@pytest.mark.parametrize("column", ["p", "station", "name", "grade", "upgrades", "is_default"])
def test_each_phone_card_shows_the_station(column):
    found = fields_named(phone_cards(), column)
    assert len(found) == 1
    assert conditions(found[0]) == [], f"{column} shows on every card"


def test_phone_card_shows_the_default_upgrade_only_on_a_default_station():
    found = fields_named(phone_cards(), "default_upgrade")
    assert len(found) == 1
    tests = conditions(found[0])
    assert tests == ["row.is_default"]
    assert holds(tests[0], station("Generator", is_default=True))
    assert not holds(tests[0], station("Gunnery", default_upgrade="left over"))


@pytest.mark.parametrize("column", ["damage", "range", "weapon_traits"])
def test_a_gunnery_card_shows_its_weapon(column):
    found = fields_named(phone_cards(), column)
    assert len(found) == 1
    tests = conditions(found[0])
    assert len(tests) == 1
    assert holds(tests[0], station("Gunnery")), "an empty gunnery row still shows its weapon"
    assert not holds(tests[0], station("Generator")), "a generator has no weapon"
    assert not holds(tests[0], station("Pilot's Console", is_default=True))


def test_the_phone_keeps_a_list_to_add_and_remove_stations():
    root = parse(PHONE)
    lists = fields_named(root, "stations")
    assert len(lists) == 1
    assert "roster" in lists[0].parent.classes()


def test_desktop_shows_the_default_upgrade_only_for_default_stations():
    root = parse(DESKTOP)
    found = fields_named(root, "default_upgrade")
    assert len(found) == 1
    repeat = enclosing(found[0], "g-repeat")
    assert repeat is not None and repeat.attrs["over"] == "stations"
    assert conditions(found[0]) == ["row.is_default"]
    lists = fields_named(root, "stations")
    assert len(lists) == 1 and "stations" in lists[0].parent.classes()


def hidden_cells(css, wrapper):
    """The nth-child cells a stylesheet hides inside `.rows.<wrapper>`."""
    hidden = set()
    for selectors, body in re.findall(r"([^{}]+)\{([^}]*)\}", css):
        if "display: none" not in body:
            continue
        hidden |= {int(n) for n in re.findall(
            rf"\.rows\.{wrapper} \.gc-list > div > div > div:nth-child\((\d+)\)", selectors)}
    return hidden


def test_desktop_station_table_hides_only_the_default_upgrade():
    css = (FOLDER / "starfinder-2e-starship.css").read_text(encoding="utf-8")
    hidden = hidden_cells(css, "stations")
    assert {COLUMNS[n - 1] for n in hidden} == {"default_upgrade"}


def test_phone_roster_hides_only_what_the_cards_show():
    css = (FOLDER / "starfinder-2e-starship.mobile.css").read_text(encoding="utf-8")
    hidden = {COLUMNS[n - 1] for n in hidden_cells(css, "roster")}
    assert hidden == {"grade", "upgrades", "default_upgrade", "damage", "range", "weapon_traits"}
    card = phone_cards()
    for column in hidden:
        assert fields_named(card, column), f"{column} is hidden in the roster but not on the card"


# --- defenses ---------------------------------------------------------------------

def section_of(root, tag, name):
    found = [n for n in root.walk() if n.tag == tag and n.attrs.get("name") == name]
    assert len(found) == 1, f"{name} placed {len(found)} times"
    return enclosing(found[0], "section")


@pytest.mark.parametrize("term", ["frame_ac", "piloting_dc", "helmed_ac", "evade", "in_cover", "cover_bonus"])
def test_armor_class_terms_sit_beside_it(layout, term):
    assert section_of(layout, "g-field", term) is section_of(layout, "g-value", "armor_class")


@pytest.mark.parametrize("save", ["fortitude", "reflex", "will"])
def test_each_save_sits_beside_its_base_and_helmed_bonus(layout, save):
    box = section_of(layout, "g-value", save)
    assert section_of(layout, "g-field", f"{save}_base") is box
    assert section_of(layout, "g-field", f"helmed_{save}") is box


def test_recovery_dc_shows_only_while_compromised(layout):
    found = [n for n in layout.walk() if n.tag == "g-value" and n.attrs.get("name") == "recovery_dc"]
    assert len(found) == 1
    assert conditions(found[0]) == ["compromised > 0"]
    pips = [n for n in layout.walk() if n.tag == "g-pips"]
    assert [(p.attrs["count"], p.attrs["value"], p.attrs.get("label")) for p in pips] == [
        ("10", "compromised", "Compromised")]


# --- stylesheets, safety and identity --------------------------------------------

def test_each_layout_has_its_own_root_class():
    assert parse(DESKTOP).children[0].classes() == ["sheet-sfs"]
    assert parse(PHONE).children[0].classes() == ["sheet-sfs-m"]


def test_phone_stylesheet_stands_alone():
    css = (FOLDER / "starfinder-2e-starship.mobile.css").read_text(encoding="utf-8")
    assert not re.search(r"\.sheet-sfs(?!-m)", css), "the phone stylesheet styles the desktop root"
    assert ".sheet-sfs-m" in css


def test_no_images_links_or_scripts(layout):
    assert not [n.tag for n in layout.walk() if n.tag in {"img", "a", "script", "style", "iframe"}]


def test_readme_records_source_and_credit():
    readme = (FOLDER / "README.md").read_text(encoding="utf-8")
    flat = " ".join(line.lstrip("> ").strip() for line in readme.splitlines())
    assert "Starfinder Tech Core" in readme and "Tactical Starship Combat" in readme
    assert "https://2e.aonsrd.com/rules/1329" in readme
    assert "## Where each value comes from" in readme and "## Licence" in readme
    assert SHEET["attribution"] in " ".join(flat.split())


def test_sheet_links_its_layouts():
    assert SHEET["layout_file"] == DESKTOP and SHEET["styles_file"] == "starfinder-2e-starship.css"
    assert "mobile_layout_file" not in SHEET and "mobile_styles_file" not in SHEET
    for name in (DESKTOP, "starfinder-2e-starship.css", PHONE, "starfinder-2e-starship.mobile.css"):
        assert (FOLDER / name).is_file()
