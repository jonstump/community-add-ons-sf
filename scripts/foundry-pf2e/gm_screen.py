#!/usr/bin/env python3
"""Write the two Conditions panels of the Starfinder 2E GM screen preset.

    python3 scripts/foundry-pf2e/gm_screen.py /path/to/pf2e [--preset PATH]

The two `Conditions…` reference panels of
`gm-screens/starfinder-2e/starfinder-2e.json` are **generated**, in board
order, from Foundry VTT's condition data: this script sets their `title` and
`config.sections` and nothing else, so the board layout, the party and
initiative panels and the scratch note stay hand-written. Do not hand-edit
those two panels; change Foundry or this script and run it again, then run
`scripts/build_index.py`.

`--preset` names the preset to rewrite and defaults to the one above; it
exists so a run can target a scratch copy or a test fixture.

The data is read from this commit of https://github.com/foundryvtt/pf2e:

    git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
    cd pf2e
    git checkout 6b1bc5fd06080261a9ace4ab31307a9173a65f33
    git sparse-checkout set packs/pf2e/conditions packs/sf2e/conditions static/lang

A condition is kept when it is ORC and from one of the two Player Cores:
*Starfinder Player Core* (`packs/sf2e/conditions/`) or *Pathfinder Player
Core* (`packs/pf2e/conditions/`); items from any other book are left out,
and a Starfinder item wins a name clash. Both the `sf2e` and the `pf2e`
Reserved Material denylists apply, to names and to text. What is kept is
sorted by name and split alphabetically in half, rounded up: the first half
to the first panel, the rest to the second, each titled from the first
letters of its first and last condition.

Text cleaning and the denylists come from `import_pf2e.py` next door, so a
fix to its `text()` reaches the packs and the preset together. Standard
library only.
"""
# Governing: ADR-0002, SPEC-0006
from __future__ import annotations

import argparse
import glob
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import import_pf2e

ROOT = pathlib.Path(__file__).resolve().parents[2]
PRESET = ROOT / "gm-screens" / "starfinder-2e" / "starfinder-2e.json"

# The two books the panels take, as each pack directory's items record them.
# Governing: SPEC-0006 REQ "Conditions From Foundry's ORC Data"
BOOKS = {"sf2e": "Starfinder Player Core", "pf2e": "Pathfinder Player Core"}

# Grimoire's limits on a reference panel (schema/gm-screen.schema.json):
# 30 sections, 8,000 characters of text in one, 60,000 in the panel.
MAX_SECTIONS = 30
MAX_SECTION_TEXT = 8_000
MAX_PANEL_TEXT = 60_000

_LOCALIZE = re.compile(r"@Localize\[([^\]]+)\](?:\{([^}]*)\})?")


def read_json(path: pathlib.Path):
    """One Foundry or preset file, or a one-line error naming it."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        # Governing: SPEC-0006 REQ "Error Handling Standards"
        import_pf2e.fail(f"error: {path}: {error}")


# --- inputs ----------------------------------------------------------------------


def check_source(source: pathlib.Path) -> tuple[dict, dict]:
    """The checkout's condition packs and language files, or an error."""
    for system in sorted(BOOKS):
        directory = source / "packs" / system / "conditions"
        if not directory.is_dir():
            # Governing: SPEC-0006 REQ "Error Handling Standards"
            import_pf2e.fail(f"error: {directory}: not found "
                             f"(sparse-checkout packs/{system}/conditions?)")
    languages = {}
    for name in ("en", "sf2e-overrides-en"):
        path = source / "static" / "lang" / f"{name}.json"
        if not path.is_file():
            import_pf2e.fail(f"error: {path}: not found "
                             "(sparse-checkout static/lang?)")
        languages[name] = read_json(path)
    return languages["en"], languages["sf2e-overrides-en"]


def read_preset(path: pathlib.Path) -> tuple[dict, list[int]]:
    """The preset, and the indices of its two Conditions panels.

    The generator owns a panel by its title prefix, so hand-moved panels and
    edited stats survive a run; exactly two such panels are required, so a
    hand-renamed or deleted one is an error rather than a silent surprise.
    """
    # Governing: SPEC-0006 REQ "Generator"
    preset = read_json(path)
    panels = preset.get("panels") if isinstance(preset, dict) else None
    if not isinstance(panels, list):
        import_pf2e.fail(f"error: {path}: no panels list")
    for index, panel in enumerate(panels):
        if not isinstance(panel, dict):
            # Governing: SPEC-0006 REQ "Error Handling Standards"
            import_pf2e.fail(f"error: {path}: panel {index + 1} is not an object")
    indices = [index for index, panel in enumerate(panels)
               if panel.get("kind") == "reference"
               and str(panel.get("title", "")).startswith("Conditions")]
    if len(indices) != 2:
        import_pf2e.fail(f"error: {path}: found {len(indices)} Conditions "
                         "panels, need exactly 2")
    return preset, indices


# --- selecting conditions ----------------------------------------------------------


def select(source: pathlib.Path) -> tuple[list[dict], list[tuple[str, str]]]:
    """The Player Core ORC conditions of both directories, and the skips.

    Starfinder's items are read last so they win a name clash. Returns the
    kept items and, for the run's report, each skipped condition with the
    reason: the book it comes from, `not ORC`, or `reserved name`.
    """
    # Governing: SPEC-0006 REQ "Conditions From Foundry's ORC Data"
    # The filters below read the denylist by name, so both games' lists go
    # into import_pf2e.RESERVED once, before any text is looked at.
    pf = import_pf2e.reserved("pf2e")
    sf = import_pf2e.reserved("sf2e")
    import_pf2e.RESERVED = re.compile(f"(?:{pf.pattern})|(?:{sf.pattern})")

    kept: dict[str, dict] = {}
    skipped: list[tuple[str, str]] = []
    for system in ("pf2e", "sf2e"):
        for path in sorted(glob.glob(str(source / "packs" / system / "conditions"
                                           / "**" / "*.json"), recursive=True)):
            item = read_json(pathlib.Path(path))
            if not isinstance(item, dict) or "system" not in item:
                continue
            name = item.get("name")
            if not isinstance(name, str) or not name or not isinstance(item["system"], dict):
                # Governing: SPEC-0006 REQ "Error Handling Standards"
                import_pf2e.fail(f"error: {path}: not a condition item "
                                 "(no name, or no system object)")
            publication = item["system"].get("publication") or {}
            if publication.get("title") != BOOKS[system]:
                skipped.append((name, publication.get("title") or "no book"))
                continue
            if publication.get("license") != "ORC":
                skipped.append((name, "not ORC"))
                continue
            # An entry named after either setting's world is Reserved Material
            # in its name, so it is left out whole.
            if import_pf2e.RESERVED.search(name):
                skipped.append((name, "reserved name"))
                continue
            kept[name] = item
    return list(kept.values()), skipped


# --- text --------------------------------------------------------------------------


def resolve(value: str, name: str, en: dict, overrides: dict) -> str:
    """`@Localize[key]` replaced by the key's HTML, Starfinder's first.

    A label in braces after the macro wins, as elsewhere in the converter;
    otherwise the overrides file is read first, so Sickened says serums.
    """
    # Governing: SPEC-0006 REQ "Condition Text"
    def replace(match: re.Match) -> str:
        if match.group(2):
            return match.group(2)
        key = match.group(1)
        for table in (overrides, en):
            node = table
            for part in key.split("."):
                node = node.get(part) if isinstance(node, dict) else None
                if node is None:
                    break
            if isinstance(node, str):
                return node
        import_pf2e.fail(f"error: {name}: @Localize[{key}] is in neither "
                         "language file")

    return _LOCALIZE.sub(replace, value or "")


def sections(items: list[dict], en: dict, overrides: dict) -> list[dict]:
    """One panel section per condition, cleaned the way the packs' text is.

    Empty or over-long text stops the run: a section is never written empty
    or cut short. Grimoire gives a section without an id a random one, so a
    preset it loaded could never match its file and regenerating would not be
    stable; the slug ids match the hand-written presets.
    """
    # Governing: SPEC-0006 REQ "Condition Text"
    result = []
    for item in items:
        name = item["name"]
        html = (item["system"].get("description") or {}).get("value") or ""
        body = import_pf2e.scrub(import_pf2e.text(resolve(html, name, en, overrides)))
        if not body:
            import_pf2e.fail(f"error: {name}: no rules text after cleaning")
        if len(body) > MAX_SECTION_TEXT:
            import_pf2e.fail(f"error: {name}: text is {len(body)} characters, "
                             f"over the {MAX_SECTION_TEXT}-character limit")
        result.append({"id": import_pf2e.slug(name), "title": name, "text": body})
    return result


# --- panels --------------------------------------------------------------------------


def split(result: list[dict]) -> list[list[dict]]:
    """The sections sorted by name and cut into the two panels' halves."""
    # Governing: SPEC-0006 REQ "Two Alphabetical Conditions Panels"
    result = sorted(result, key=lambda section: section["title"].casefold())
    if len(result) > 2 * MAX_SECTIONS:
        import_pf2e.fail(f"error: {len(result)} conditions: the two panels "
                         f"hold at most {2 * MAX_SECTIONS}")
    cut = (len(result) + 1) // 2
    halves = [result[:cut], result[cut:]]
    for index, half in enumerate(halves):
        title = panel_title(half, halves[1 - index])
        if len(half) > MAX_SECTIONS:
            import_pf2e.fail(f"error: {title}: {len(half)} sections, over "
                             f"the limit of {MAX_SECTIONS}")
        size = sum(len(section["text"]) for section in half)
        if size > MAX_PANEL_TEXT:
            import_pf2e.fail(f"error: {title}: sections hold {size} characters, "
                             f"over the panel limit of {MAX_PANEL_TEXT}")
    return halves


def panel_title(half: list[dict], other: list[dict]) -> str:
    """`Conditions X–Y`, from the first letters of the panel's ends.

    A panel with nothing in it takes the other panel's letters, so a run on
    a tiny fixture still titles both panels.
    """
    names = [section["title"] for section in half] or [section["title"] for section in other]
    if not names:
        return "Conditions"
    return f"Conditions {names[0][0]}–{names[-1][0]}"


def write(preset: dict, indices: list[int], halves: list[list[dict]], path: pathlib.Path) -> None:
    """Set the two panels' title and sections, in board order, once."""
    # Governing: SPEC-0006 REQ "Generator"
    for index, half in zip(indices, halves):
        panel = preset["panels"][index]
        panel["title"] = panel_title(half, halves[1 - indices.index(index)])
        panel.setdefault("config", {})["sections"] = half
    path.write_text(json.dumps(preset, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


# --- the run ---------------------------------------------------------------------------


def run(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(
        description="Generate the Starfinder 2E GM screen's Conditions panels "
                    "from a sparse checkout of foundryvtt/pf2e.")
    parser.add_argument("source", help="path to that checkout")
    parser.add_argument("--preset", type=pathlib.Path, default=PRESET,
                        help="preset to rewrite (default: %(default)s)")
    args = parser.parse_args(argv)

    # Every check runs before anything is written, so a failing run leaves the
    # preset exactly as it found it.
    # Governing: SPEC-0006 REQ "Error Handling Standards"
    en, overrides = check_source(pathlib.Path(args.source))
    preset, indices = read_preset(args.preset)

    # Governing: SPEC-0006 REQ "Conditions From Foundry's ORC Data"
    items, skipped = select(pathlib.Path(args.source))
    # Governing: SPEC-0006 REQ "Condition Text"
    result = sections(items, en, overrides)
    # Governing: SPEC-0006 REQ "Two Alphabetical Conditions Panels"
    halves = split(result)

    write(preset, indices, halves, args.preset)

    for index, half in zip(indices, halves):
        print(f"{preset['panels'][index]['title']}: {len(half)} sections")
    for name, reason in skipped:
        print(f"skipped: {name} ({reason})")


if __name__ == "__main__":
    run(sys.argv[1:])
