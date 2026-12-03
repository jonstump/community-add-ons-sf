#!/usr/bin/env python3
"""Write the starfinder-2e-starship sheet's generated formulas from Tech Core's tables.

    python3 scripts/starfinder-2e-starship/generate.py          # rewrite the sheet
    python3 scripts/starfinder-2e-starship/generate.py --check  # exit 1 if it is stale

A starship's Hull Points, Shield Points, AC, saves and Speed come from its
frame and its level: Tech Core gives each frame a twenty-row table. Typing those
420 numbers into formulas by hand is how mistakes get in, so they live here as
data, and this script writes each statistic's `default_from` into
character-sheets/starfinder-2e-starship/starfinder-2e-starship.json.

The same goes for the level-driven parts of the battle stations: the pilot's
console's Helmed AC and Reflex bonuses, and each station row's grade, which
follows the Weapons or Systems track for its station type.

The sheet JSON is kept by hand. This script only sets the `default_from` of the
fields and list columns it owns (see formulas() and column_formulas() below),
and refuses to run if one is missing.
Change a table, run it, then run `scripts/build_index.py`.

Each per-level lookup is a balanced comparison on level
(`level <= 10 ? (level <= 5 ? ... : ...) : ...`), not a twenty-deep chain, so
every formula stays well inside Grimoire's 64-level, 20,000-character limits.
Levels that share a value are merged first, so Speed is only a few branches.

Standard library only.
"""
# Governing: SPEC-0004 REQ "Generated Frame Formulas", REQ "Frame Statistics",
#   REQ "Armor Class", REQ "Saving Throws", REQ "Battle Stations"
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SHEET = ROOT / "character-sheets" / "starfinder-2e-starship" / "starfinder-2e-starship.json"

# Grimoire's limits on one expression (backend/services/characters/expressions.py).
MAX_DEPTH = 64
MAX_LENGTH = 20_000

# Source: Starfinder Tech Core, "Tactical Starship Combat", Frames: Bulwark
# (pg. 197), Explorer (pg. 198) and Skirmisher (pg. 199), each frame's
# "Statistics by Level" table, as published on Archives of Nethys
# (https://2e.aonsrd.com/tactical-starship-combat/frames/). Numbers only.
# One row per level, 1 to 20:
#   (Hull Points, Shield Points, AC, Fortitude, Reflex, Will, Speed in zones)
FRAMES: dict[str, list[tuple[int, int, int, int, int, int, int]]] = {
    "Bulwark": [
        (27, 10, 17, 9, 6, 8, 2),
        (42, 14, 18, 10, 7, 9, 2),
        (57, 18, 19, 11, 10, 10, 2),
        (72, 22, 20, 12, 11, 11, 2),
        (92, 31, 21, 14, 13, 13, 2),
        (108, 36, 22, 15, 14, 14, 2),
        (124, 41, 25, 18, 15, 15, 2),
        (140, 46, 26, 19, 16, 16, 2),
        (156, 51, 27, 20, 17, 17, 2),
        (172, 66, 28, 21, 18, 19, 3),
        (188, 72, 29, 22, 19, 22, 3),
        (204, 78, 30, 23, 20, 23, 3),
        (220, 84, 33, 24, 21, 24, 3),
        (236, 90, 34, 25, 22, 25, 3),
        (267, 96, 35, 29, 24, 26, 3),
        (284, 102, 36, 30, 25, 27, 3),
        (301, 108, 39, 31, 26, 28, 3),
        (318, 114, 40, 32, 27, 29, 3),
        (335, 120, 41, 33, 28, 30, 4),
        (372, 146, 42, 35, 29, 32, 4),
    ],
    "Explorer": [
        (24, 11, 15, 8, 6, 9, 3),
        (36, 16, 16, 9, 7, 10, 3),
        (48, 21, 17, 10, 10, 11, 3),
        (60, 26, 18, 11, 11, 12, 3),
        (77, 36, 20, 13, 13, 14, 3),
        (90, 42, 21, 14, 14, 15, 3),
        (103, 48, 24, 15, 15, 18, 4),
        (116, 54, 25, 16, 16, 19, 4),
        (129, 60, 26, 17, 17, 20, 4),
        (142, 66, 28, 18, 19, 21, 4),
        (155, 72, 29, 21, 20, 22, 4),
        (168, 78, 30, 22, 21, 23, 4),
        (181, 84, 33, 23, 22, 24, 4),
        (194, 90, 34, 24, 23, 25, 4),
        (222, 111, 35, 26, 24, 29, 5),
        (236, 118, 36, 27, 25, 30, 5),
        (250, 125, 39, 28, 26, 31, 5),
        (264, 132, 40, 29, 27, 32, 5),
        (278, 139, 41, 30, 28, 33, 5),
        (292, 166, 43, 31, 30, 35, 5),
    ],
    "Skirmisher": [
        (22, 8, 16, 6, 9, 8, 5),
        (32, 12, 17, 7, 10, 9, 5),
        (42, 16, 18, 10, 11, 10, 5),
        (52, 20, 19, 11, 12, 11, 5),
        (67, 29, 21, 13, 14, 13, 5),
        (78, 34, 22, 14, 15, 14, 5),
        (89, 39, 25, 15, 18, 15, 6),
        (100, 44, 26, 16, 19, 16, 6),
        (111, 49, 27, 17, 20, 17, 6),
        (122, 64, 28, 18, 21, 19, 6),
        (133, 70, 29, 19, 22, 22, 6),
        (144, 76, 30, 20, 23, 23, 6),
        (155, 82, 33, 21, 24, 24, 6),
        (166, 88, 34, 22, 25, 25, 6),
        (192, 94, 36, 24, 29, 26, 7),
        (204, 100, 37, 25, 30, 27, 7),
        (216, 106, 40, 26, 31, 28, 7),
        (228, 112, 41, 27, 32, 29, 7),
        (240, 118, 42, 28, 33, 30, 7),
        (252, 144, 44, 29, 35, 32, 7),
    ],
}

# Same pages: each frame's sensor range in zones. The tables give no later
# values, so the sheet uses this at every level and the player can override it.
SENSOR_RANGE = {"Bulwark": 5, "Explorer": 6, "Skirmisher": 4}

# Same pages: every frame has four expansion bays.
EXPANSION_BAYS = {"Bulwark": 4, "Explorer": 4, "Skirmisher": 4}

# Sheet field -> column of the FRAMES rows.
TABLE_FIELDS = {
    "hull_max": 0,
    "shields_max": 1,
    "frame_ac": 2,
    "fortitude_base": 3,
    "reflex_base": 4,
    "will_base": 5,
    "speed": 6,
}

# Station grades, lowest first.
GRADES = ["Commercial", "Tactical", "Advanced", "Superior", "Elite", "Ultimate", "Paragon"]

# Source: Starfinder Tech Core, "Tactical Starship Combat", Battle Stations:
# the ship level at which each grade (GRADES order) becomes available. Weapon
# stations follow one track and system stations the other.
TRACKS = {
    "Weapons": [1, 2, 4, 10, 12, 16, 19],
    "Systems": [1, 2, 5, 8, 11, 14, 18],
}

# Station type (the `station` column's options) -> its track. "Other" has
# none, so its grade is left for the player.
STATION_TRACK = {
    "Gunnery": "Weapons",
    "Drone Console": "Weapons",
    "Pilot's Console": "Systems",
    "Generator": "Systems",
    "Scanners": "Systems",
    "Magic Conduit": "Systems",
}

# Source: same section, Pilot's Console
# (https://2e.aonsrd.com/tactical-starship-combat/battle-stations/5-pilots-console):
# the item bonus its grade (GRADES order) gives the helmed ship's AC and Reflex.
# The console follows the Systems track, so these default from the ship's level.
HELMED = {
    "helmed_ac": [0, 0, 1, 1, 2, 2, 3],
    "helmed_reflex": [0, 0, 0, 1, 1, 2, 3],
}


def per_level(starts: list[int], values: list) -> list:
    """The value at each level 1 to 20, given the level each value starts at."""
    return [values[max(i for i, start in enumerate(starts) if start <= level)]
            for level in range(1, 21)]


def runs(values: list[int]) -> list[tuple[int, int]]:
    """Merge levels that share a value: [(last level of the run, value), ...]."""
    merged: list[tuple[int, int]] = []
    for level, value in enumerate(values, start=1):
        if merged and merged[-1][1] == value:
            merged[-1] = (level, value)
        else:
            merged.append((level, value))
    return merged


def by_level(segments: list[tuple[int, int]]) -> tuple[str, int]:
    """A balanced lookup on `level` over the runs, and its nesting depth."""
    if len(segments) == 1:
        return str(segments[0][1]), 1
    middle = len(segments) // 2
    split = segments[middle - 1][0]
    low, low_depth = by_level(segments[:middle])
    high, high_depth = by_level(segments[middle:])
    return f"(level <= {split} ? {low} : {high})", 1 + max(low_depth, high_depth)


def by_frame(branches: dict[str, tuple[str, int]]) -> tuple[str, int]:
    """One branch per frame, in table order; any other frame gives ''."""
    formula, depth = "''", 1
    for frame in reversed(list(FRAMES)):
        branch, branch_depth = branches[frame]
        formula = f"frame == '{frame}' ? {branch} : {formula}"
        depth = 1 + max(branch_depth, depth)
    return formula, depth


def formulas() -> dict[str, str]:
    """Every generated `default_from`, keyed by sheet field."""
    for frame, rows in FRAMES.items():
        if len(rows) != 20 or any(len(row) != 7 for row in rows):
            raise SystemExit(f"error: the {frame} table needs 20 rows of 7 numbers")

    if any(len(bonuses) != len(GRADES) for bonuses in HELMED.values()):
        raise SystemExit(f"error: each Helmed bonus needs one value per grade ({len(GRADES)})")

    out: dict[str, tuple[str, int]] = {}
    for field, column in TABLE_FIELDS.items():
        out[field] = by_frame({f: by_level(runs([r[column] for r in rows]))
                               for f, rows in FRAMES.items()})
    out["sensor_range"] = by_frame({f: (str(v), 1) for f, v in SENSOR_RANGE.items()})
    out["bay_slots"] = by_frame({f: (str(v), 1) for f, v in EXPANSION_BAYS.items()})
    for field, bonuses in HELMED.items():
        out[field] = by_level(runs(per_level(TRACKS["Systems"], bonuses)))
    return _checked(out)


def column_formulas() -> dict[tuple[str, str], str]:
    """Every generated list-column `default_from`, keyed by (field, column).

    A station row's grade reads the row's own `station` column and the ship's
    `level`. Station names go in double quotes, since one has an apostrophe.
    """
    for track, starts in TRACKS.items():
        if len(starts) != len(GRADES) or starts != sorted(starts) or starts[0] != 1:
            raise SystemExit(f"error: the {track} track needs {len(GRADES)} rising levels from 1")
    if set(STATION_TRACK.values()) != set(TRACKS):
        raise SystemExit("error: every track needs at least one station type")

    formula, depth = "''", 1
    for track in reversed(list(TRACKS)):
        stations = [name for name, its in STATION_TRACK.items() if its == track]
        test = " or ".join(f'station == "{name}"' for name in stations)
        branch, branch_depth = by_level(runs(
            [f"'{grade}'" for grade in per_level(TRACKS[track], GRADES)]))
        formula = f"{test} ? {branch} : {formula}"
        depth = 1 + max(branch_depth, depth, len(stations) + 1)
    return _checked({("stations", "grade"): (formula, depth)})


def _checked(out: dict) -> dict:
    """Refuse any formula near Grimoire's limits; return the bare formulas."""
    for field, (formula, depth) in out.items():
        if depth > MAX_DEPTH // 2 or len(formula) > MAX_LENGTH // 4:
            raise SystemExit(f"error: {field}'s formula is too deep or long "
                             f"({depth} levels, {len(formula)} characters)")
    return {field: formula for field, (formula, _) in out.items()}


def render() -> str:
    """The sheet JSON with every generated formula in place."""
    sheet = json.loads(SHEET.read_text(encoding="utf-8"))
    fields = sheet.get("fields", {})
    for field, formula in formulas().items():
        if field not in fields:
            raise SystemExit(f"error: {SHEET.name} has no field {field!r} to fill")
        fields[field]["default_from"] = formula
    for (field, key), formula in column_formulas().items():
        columns = [c for c in fields.get(field, {}).get("columns", []) if c.get("key") == key]
        if len(columns) != 1:
            raise SystemExit(f"error: {SHEET.name} has no list column {field}.{key} to fill")
        columns[0]["default_from"] = formula
    return json.dumps(sheet, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    text = render()
    current = SHEET.read_text(encoding="utf-8")
    if "--check" in argv:
        if text != current:
            print(f"{SHEET.relative_to(ROOT)} is stale: run {pathlib.Path(__file__).relative_to(ROOT)}")
            return 1
        print(f"{SHEET.relative_to(ROOT)} is up to date.")
        return 0
    if text != current:
        SHEET.write_text(text, encoding="utf-8")
        print(f"Wrote {SHEET.relative_to(ROOT)}")
    else:
        print(f"{SHEET.relative_to(ROOT)} unchanged.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
