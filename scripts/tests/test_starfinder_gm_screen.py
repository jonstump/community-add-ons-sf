"""Tests for scripts/foundry-pf2e/gm_screen.py and the preset it fills.

Grimoire's contract tests (the grimoire-contract job) prove the preset loads
as a board and its party stats match the sheet. These check what that job does
not: that the committed preset holds the thirteen panels, positions and party
stats SPEC-0006 lists, the two conditions tables, each owned panel's sections
in the page list's order, ids that are slugs of their titles, clean text, and
well formed Markdown tables; and that the generator, run against a small
invented Foundry tree, takes only the listed pages, prefers the Starfinder
language overrides, converts tables with merged cells, splits over-long pages
at their headings, rewrites only the panels it owns, and is byte-for-byte
stable across two runs.

The fixture tree under scripts/tests/fixtures/starfinder-2e-gm-screen/ holds
invented text only, never Foundry's or Paizo's. The generator's page list is
fixed in the script, so these tests bring their own small list and patch the
module's PAGES for each run rather than match the real 45 page names.
"""
# Governing: ADR-0002 (Starfinder 2E GM screen preset)
# Implements: SPEC-0006 REQ "Tests", REQ "Error Handling Standards"
import copy
import importlib.util
import io
import json
import re
import shutil
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[2]
PRESET = REPO / "gm-screens" / "starfinder-2e" / "starfinder-2e.json"
FIXTURE = REPO / "scripts" / "tests" / "fixtures" / "starfinder-2e-gm-screen"

_spec = importlib.util.spec_from_file_location(
    "gm_screen", REPO / "scripts" / "foundry-pf2e" / "gm_screen.py")
gm_screen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gm_screen)

COMMITTED = json.loads(PRESET.read_text(encoding="utf-8"))
JOURNAL = json.loads((FIXTURE / "packs" / "sf2e" / "journals" / "gm-screen.json").read_text(encoding="utf-8"))
EN = json.loads((FIXTURE / "static" / "lang" / "en.json").read_text(encoding="utf-8"))
OVERRIDES = json.loads((FIXTURE / "static" / "lang" / "sf2e-overrides-en.json").read_text(encoding="utf-8"))
FIXTURE_TEXTS = {page["name"]: page["text"]["content"] for page in JOURNAL["pages"]}

#: The tests' own small page list, in the generator's shape: journal page
#: name, its book, its panel. The fixture journal's "Garage Notes" page is
#: deliberately not listed, and the books named here are invented.
FIXTURE_PAGES = [
    (gm_screen.CONDITIONS, "Invented Core Rulebook", gm_screen.CONDITIONS),
    ("Simple Checks", "Invented GM Guide", "Checks and DCs"),
    ("Wound Care", "Invented Core Rulebook", "Dying and Recovery"),
    ("Encounter Cost", "Invented GM Guide", "Building Encounters"),
    ("Maneuvers", "Invented Core Rulebook", "Combat"),
    ("Long Watch", "Invented GM Guide", "Senses and Exploration"),
    ("Crafting", "Invented Core Rulebook", "Skills and Downtime"),
    ("Signal Work", "Invented GM Guide", "Starfinder"),
    ("Pursuits", "Invented Core Rulebook", "Subsystems"),
]

#: SPEC-0006 REQ "Board Layout": kind, title, x, y, w, h. The two conditions
#: panels' titles are generated, so they carry `None` and are checked to begin
#: with "Conditions".
LAYOUT = [
    ("party", "Party", 0, 0, 12, 4),
    ("initiative", "Initiative", 0, 4, 4, 12),
    ("reference", None, 4, 4, 4, 12),
    ("reference", None, 8, 4, 4, 12),
    ("reference", "Checks and DCs", 0, 16, 4, 10),
    ("reference", "Dying and Recovery", 4, 16, 4, 10),
    ("reference", "Building Encounters", 8, 16, 4, 10),
    ("reference", "Combat", 0, 26, 4, 12),
    ("reference", "Senses and Exploration", 4, 26, 4, 12),
    ("reference", "Skills and Downtime", 8, 26, 4, 12),
    ("reference", "Starfinder", 0, 38, 4, 12),
    ("reference", "Subsystems", 4, 38, 4, 12),
    ("scratch", "Scratch note", 8, 38, 4, 6),
]

#: SPEC-0006 REQ "Party Panel": label, value, max, style, in this order.
PARTY_STATS = [
    ("HP", "hp_current", "hp_max", "number"),
    ("Temp HP", "hp_temp", None, "number"),
    ("AC", "armor_class", None, "number"),
    ("Perception", "perception", None, "number"),
    ("Fortitude", "fortitude", None, "number"),
    ("Reflex", "reflex", None, "number"),
    ("Will", "will", None, "number"),
    ("Class DC", "class_dc", None, "number"),
    ("Hero Points", "hero_points", 3, "pips"),
    ("Dying", "dying", 4, "pips"),
    ("Wounded", "wounded", None, "number"),
]

TAG = re.compile(r"<[a-zA-Z/!][^>]*>")
MACRO = re.compile(r"@\w+\[")
SPLIT_SUFFIX = re.compile(r" \(\d+\)$")
SEPARATOR_CELL = re.compile(r":?-+:?")


def slug(text):
    """import_pf2e.slug's shape, reimplemented so the check stands alone."""
    text = text.lower().replace("'", "").replace("\u2019", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def sections_of(preset, title):
    """One panel's sections, by its title."""
    panel = next(panel for panel in preset["panels"] if panel["title"] == title)
    return panel["config"]["sections"]


def conditions_panels(preset):
    return [panel for panel in preset["panels"]
            if panel["kind"] == "reference" and panel["title"].startswith("Conditions")]


def markdown_tables(text):
    """Every Markdown table in a text as its lines."""
    tables, current = [], []
    for line in text.split("\n"):
        if line.startswith("|"):
            current.append(line)
        elif current:
            tables.append(current)
            current = []
    if current:
        tables.append(current)
    return tables


def row_cells(line):
    """One table row's cells, split on unescaped pipes."""
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)[1:-1]]


def plain(name):
    """A condition name as written, without the unbreakable characters."""
    return name.replace("\u00a0", " ").replace("\u2060", "")


def assert_panel_limits(panels):
    """SPEC-0006 REQ "Reference Panels" panel limits; fails naming the panel."""
    for panel in panels:
        title = panel.get("title", "?")
        sections = (panel.get("config") or {}).get("sections") or []
        assert len(sections) <= 30, f"{title}: {len(sections)} sections, over the 30-section limit"
        size = sum(len(section.get("text", "")) for section in sections)
        assert size <= 60_000, f"{title}: sections hold {size} characters, over the 60,000 limit"
        for section in sections:
            assert len(section.get("text", "")) <= 8_000, \
                f'{title}: section "{section.get("title")}" is over the 8,000-character limit'


def generate(source, preset, pages=FIXTURE_PAGES):
    """One run of the generator with the module's page list patched.

    The generator's page list is fixed in the script; the tests bring their
    own small list and patch `PAGES` for the run. Returns the run's stdout.
    """
    patch = pytest.MonkeyPatch()
    patch.setattr(gm_screen, "PAGES", list(pages))
    stdout = io.StringIO()
    try:
        with redirect_stdout(stdout):
            gm_screen.run([str(source), "--preset", str(preset)])
    finally:
        patch.undo()
    return stdout.getvalue()


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    """One run of the generator against a copy of the fixture tree."""
    tmp = tmp_path_factory.mktemp("starfinder-gm-screen")
    source = tmp / "checkout"
    shutil.copytree(FIXTURE / "packs", source / "packs")
    shutil.copytree(FIXTURE / "static", source / "static")
    preset_path = tmp / "starfinder-2e.json"
    shutil.copyfile(FIXTURE / "preset.json", preset_path)
    stdout = generate(source, preset_path)
    return SimpleNamespace(source=source, preset_path=preset_path,
                           preset=json.loads(preset_path.read_text(encoding="utf-8")),
                           stdout=stdout)


# --- the committed preset ----------------------------------------------------------------


def test_the_preset_holds_the_thirteen_panels_of_the_spec():
    # Governing: SPEC-0006 REQ "Board Layout"
    panels = COMMITTED["panels"]
    assert len(panels) == len(LAYOUT)
    for panel, (kind, title, x, y, w, h) in zip(panels, LAYOUT):
        assert panel["kind"] == kind, panel
        if title is None:
            assert panel["title"].startswith("Conditions"), panel
        else:
            assert panel["title"] == title, panel
        assert (panel["x"], panel["y"], panel["w"], panel["h"]) == (x, y, w, h), panel["title"]
        assert panel["x"] + panel["w"] <= 12, panel["title"]
    assert not {"table", "counter", "clocks", "pools", "note"} & {panel["kind"] for panel in panels}
    for index, first in enumerate(panels):
        for second in panels[index + 1:]:
            overlaps = (first["x"] < second["x"] + second["w"] and second["x"] < first["x"] + first["w"]
                        and first["y"] < second["y"] + second["h"] and second["y"] < first["y"] + first["h"])
            assert not overlaps, (first["title"], second["title"])


def test_the_party_panel_holds_the_eleven_stats():
    # Governing: SPEC-0006 REQ "Party Panel"
    (party,) = [panel for panel in COMMITTED["panels"] if panel["kind"] == "party"]
    assert party["config"]["include_inactive"] is False
    stats = party["config"]["stats"]
    assert len(stats) == len(PARTY_STATS)
    for stat, (label, value, maximum, style) in zip(stats, PARTY_STATS):
        assert (stat["label"], stat["value"], stat["max"], stat["style"]) == (label, value, maximum, style), stat


def test_the_conditions_panels_hold_the_summary_tables():
    # Governing: SPEC-0006 REQ "Conditions Summary Panels"
    panels = conditions_panels(COMMITTED)
    assert len(panels) == 2
    counts, names = [], []
    for panel in panels:
        (section,) = panel["config"]["sections"]
        assert section["title"] == "", panel["title"]  # untitled: Grimoire would repeat the panel's title
        lines = section["text"].split("\n")
        assert lines[0] == "| Condition | Rules |", panel["title"]
        assert row_cells(lines[1]) == ["---", "---"], panel["title"]
        rows = [row_cells(line) for line in lines[2:] if line]
        counts.append(len(rows))
        names += [plain(row[0]) for row in rows]
    assert counts == [15, 14]  # the first panel takes the first half, rounded up
    for name in ("Glitching", "Suppressed", "Untethered"):
        assert name in names, name


def test_the_owned_panel_sections_follow_the_page_list():
    # Governing: SPEC-0006 REQ "Reference Panels"
    for title, tabbed in gm_screen.PANELS.items():
        sections = sections_of(COMMITTED, title)
        pages = [name for name, _book, panel in gm_screen.PAGES if panel == title]
        if not tabbed:
            assert len(sections) == 1, title
            assert sections[0]["title"] == "", title
            positions = []
            for name in pages:
                position = sections[0]["text"].find(f"## {name}\n")
                assert position != -1, (title, name)
                positions.append(position)
            assert positions == sorted(positions), title
            continue
        titles = [section["title"] for section in sections]
        expected = []
        for name in pages:
            group = [title for title in titles if SPLIT_SUFFIX.sub("", title) == name]
            if len(group) > 1:  # a split page: consecutive "(1)", "(2)"… sections
                assert group == [f"{name} ({number})" for number in range(1, len(group) + 1)], (title, name)
            expected += group
        assert expected == titles, title  # every section belongs to a listed page, in order
        for section in sections:
            assert section["text"].startswith(f"## {section['title']}\n\n"), (title, section["title"])
    # At the pinned commit these two pages are over 8,000 characters and split.
    for title, panel in (("Traits", "Combat"), ("Chases", "Subsystems")):
        group = [section["title"] for section in sections_of(COMMITTED, panel)
                 if SPLIT_SUFFIX.sub("", section["title"]) == title]
        assert len(group) >= 2, (panel, title)


def test_sections_and_panels_stay_within_the_limits():
    # Governing: SPEC-0006 REQ "Reference Panels" (panel limits)
    assert_panel_limits(COMMITTED["panels"])


def test_a_panel_over_the_limit_is_named():
    # Governing: SPEC-0006 REQ "Tests" scenario "A panel over the limit"
    preset = copy.deepcopy(COMMITTED)
    panel = next(panel for panel in preset["panels"] if panel["title"] == "Combat")
    sections = panel["config"]["sections"]
    while len(sections) < 31:
        number = len(sections) + 1
        sections.append({"id": f"hand-edit-{number}", "title": f"Hand Edit {number}",
                         "text": f"## Hand Edit {number}\n\nInvented hand-written text."})
    with pytest.raises(AssertionError) as error:
        assert_panel_limits(preset["panels"])
    assert "Combat" in str(error.value)


def test_no_html_tag_or_macro_is_left_in_any_text():
    # Governing: SPEC-0006 REQ "Page Text"
    for panel in COMMITTED["panels"]:
        for section in (panel.get("config") or {}).get("sections") or []:
            assert not TAG.search(section["text"]), (panel["title"], section["id"])
            assert not MACRO.search(section["text"]), (panel["title"], section["id"])


def test_every_markdown_table_is_well_formed():
    # Governing: SPEC-0006 REQ "Tests" (separator row, equal cell counts)
    for panel in COMMITTED["panels"]:
        for section in (panel.get("config") or {}).get("sections") or []:
            for table in markdown_tables(section["text"]):
                assert len(table) >= 2, (panel["title"], section["id"])
                assert all(SEPARATOR_CELL.fullmatch(cell) for cell in row_cells(table[1])), \
                    (panel["title"], section["id"], table[1])
                counts = {len(row_cells(line)) for line in table}
                assert len(counts) == 1, (panel["title"], section["id"], counts)


def test_every_section_id_is_a_slug_of_its_title():
    # Governing: SPEC-0006 REQ "Reference Panels" (section ids)
    for panel in COMMITTED["panels"]:
        seen = set()
        for section in (panel.get("config") or {}).get("sections") or []:
            token = section.get("id")
            assert token, (panel["title"], section["title"])
            assert len(token) <= 40, (panel["title"], token)
            want = slug(section.get("title") or panel.get("title", ""))[:40].strip("-") or "section"
            assert token == want, (panel["title"], section["title"], token, want)
            assert token not in seen, (panel["title"], token)
            seen.add(token)


# --- the generator against the fixture tree -------------------------------------------------


def test_only_listed_pages_are_taken_and_the_rest_reported(generated):
    # Governing: SPEC-0006 REQ "Pages From the GM Screen Journal"
    assert "skipped: Garage Notes (not in the page list)" in generated.stdout
    dump = generated.preset_path.read_text(encoding="utf-8")
    assert "Garage Notes" not in dump
    assert "Sign them out in the log" not in dump  # the unlisted page's own text
    for name, _book, panel_title in FIXTURE_PAGES:
        if panel_title == gm_screen.CONDITIONS:
            continue
        panel = next(panel for panel in generated.preset["panels"] if panel["title"] == panel_title)
        sections = panel["config"]["sections"]
        if gm_screen.PANELS[panel_title]:
            assert any(SPLIT_SUFFIX.sub("", section["title"]) == name for section in sections), \
                (panel_title, name)
        else:
            assert f"## {name}\n" in sections[0]["text"], (panel_title, name)


def test_a_missing_listed_page_stops_the_run(generated, tmp_path):
    # Governing: SPEC-0006 REQ "Pages From the GM Screen Journal", REQ "Error Handling Standards"
    source = tmp_path / "checkout"
    shutil.copytree(FIXTURE / "packs", source / "packs")
    shutil.copytree(FIXTURE / "static", source / "static")
    journal_path = source / "packs" / "sf2e" / "journals" / "gm-screen.json"
    journal = json.loads(journal_path.read_text(encoding="utf-8"))
    journal["pages"] = [page for page in journal["pages"] if page["name"] != "Simple Checks"]
    journal_path.write_text(json.dumps(journal, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    preset_path = tmp_path / "preset.json"
    shutil.copyfile(FIXTURE / "preset.json", preset_path)
    before = preset_path.read_bytes()
    stderr = io.StringIO()
    with pytest.raises(SystemExit) as error, redirect_stderr(stderr):
        generate(source, preset_path)
    assert error.value.code == 1
    assert "Simple Checks" in stderr.getvalue()
    assert preset_path.read_bytes() == before  # a failing run writes nothing


def test_localize_prefers_the_overrides_file(generated):
    # Governing: SPEC-0006 REQ "Page Text" (step 1)
    (section,) = sections_of(generated.preset, "Checks and DCs")
    assert "the override value" in section["text"]  # in both files: the override wins
    assert "the base value" not in section["text"]
    assert "a target number" in section["text"]  # only in en.json
    conditions_text = "\n".join(
        section["text"]
        for panel in conditions_panels(generated.preset)
        for section in panel["config"]["sections"])
    assert "You take a -2 status penalty to Reflex checks and cannot run while chilled." in conditions_text
    assert "You take a -1 status penalty to Reflex checks while chilled." not in conditions_text
    assert "You take a -1 status penalty to skill checks while frazzled." in conditions_text  # overrides only
    # The journal's Dampened row points at a key in neither file; the run
    # corrects it to Dampened's own rules rather than fail on the key.
    assert "You take a -1 status penalty to saving throws while dampened." in conditions_text
    assert "soggy" not in conditions_text
    assert "corrected: Dampened: the journal gives the rules of soggy; using Dampened's own" in generated.stdout


def test_tables_become_markdown_with_merged_cells_repeated(generated):
    # Governing: SPEC-0006 REQ "Page Text" (step 4: colspan and rowspan)
    (section,) = [section for section in sections_of(generated.preset, "Combat")
                  if section["title"] == "Maneuvers"]
    text = section["text"]
    assert "| Maneuver | Cost | Effect |" in text
    assert "| Lock | 1 action | Hold one door shut. |" in text
    assert "| Lock | 2 actions | Hold two doors shut. |" in text  # the rowspan repeats
    assert "| Brace | Brace | Stop the deck from sliding. |" in text  # the colspan repeats
    (table,) = markdown_tables(text)
    assert {len(row_cells(line)) for line in table} == {3}  # every row as many cells


def test_the_over_long_page_is_split_at_its_headings(generated):
    # Governing: SPEC-0006 REQ "Reference Panels" (a page longer than 8,000 characters)
    sections = sections_of(generated.preset, "Senses and Exploration")
    assert [section["title"] for section in sections] == ["Long Watch (1)", "Long Watch (2)"]
    body = gm_screen.page_text("Long Watch", FIXTURE_TEXTS["Long Watch"], EN, OVERRIDES)
    limit = gm_screen.MAX_SECTION_TEXT - len(gm_screen.page_heading("Long Watch (99)"))
    assert len(body) > limit  # the page is over the limit, so the split ran
    for section in sections:
        assert len(section["text"]) <= gm_screen.MAX_SECTION_TEXT
    # No text lost: the pieces, heading stripped, are the cleaned page again.
    pieces = [section["text"][len(gm_screen.page_heading(section["title"])):] for section in sections]
    assert "\n\n".join(pieces) == body
    # The split runs at the page's own headings, not mid-paragraph: every piece
    # after the first opens at a `####` heading. (The first piece keeps the lead
    # text that sits before the page's first heading.)
    assert all(piece.startswith("#### ") for piece in pieces[1:])


def test_only_the_owned_panels_are_rewritten(generated):
    # Governing: SPEC-0006 REQ "Generator"
    original = json.loads((FIXTURE / "preset.json").read_text(encoding="utf-8"))
    assert len(generated.preset["panels"]) == len(original["panels"])
    for before, after in zip(original["panels"], generated.preset["panels"]):
        if before["kind"] in ("party", "scratch"):
            assert after == before, before["title"]  # hand-written panels kept exactly
        assert (after["kind"], after["x"], after["y"], after["w"], after["h"]) == \
               (before["kind"], before["x"], before["y"], before["w"], before["h"]), before["title"]
    for key, value in original.items():
        if key != "panels":
            assert generated.preset[key] == value, key
    dump = generated.preset_path.read_text(encoding="utf-8")
    assert "Placeholder" not in dump  # the owned panels were rewritten, not left alone
    assert [panel["title"] for panel in conditions_panels(generated.preset)] == \
           ["Conditions B–D", "Conditions E–F"]


def test_two_runs_are_byte_for_byte_identical(generated):
    # Governing: SPEC-0006 REQ "Generator" scenario "Regeneration is stable"
    first = generated.preset_path.read_bytes()
    second = generated.preset_path.parent / "second-run.json"
    shutil.copyfile(FIXTURE / "preset.json", second)
    generate(generated.source, second)
    assert second.read_bytes() == first
    third = generated.preset_path.parent / "third-run.json"
    shutil.copyfile(generated.preset_path, third)
    generate(generated.source, third)
    assert third.read_bytes() == first