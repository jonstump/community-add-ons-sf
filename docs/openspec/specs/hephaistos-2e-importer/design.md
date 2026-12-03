# Design: Hephaistos 2E Character Importer

## Context

[SPEC-0005](spec.md) adds `hephaistos-2e`, an importer that builds a
Hephaistos 2E character on the `starfinder-2e` sheet
([SPEC-0003](../starfinder-2e/spec.md)).
[ADR-0001](../../../adrs/ADR-0001-hephaistos-2e-character-importer.md) chose a
YAML importer over a script, upload only, and left the upstream
`pathbuilder-2e` importer unchanged.

The only description of the export is the export itself. One real Hephaistos
2E export, kept out of the repository in the gitignored `.sdd/hephaistos/`,
was read while writing this spec. It showed:

- Pathbuilder 2e's format: `{"success": true, "build": {...}}`, with `name`,
  `class`, `level`, `ancestry`, `heritage`, `background`, `keyability`,
  `sizeName`, `languages`, `abilities` (scores plus a `breakdown` of boosts),
  `attributes` (hit point and speed parts), `proficiencies`, `feats`,
  `specials`, `lores`, `equipment`, `weapons`, `armor`, `spellCasters`,
  `focus`, `focusPoints`, `money` and `acTotal`;
- `computers` and `piloting` among `proficiencies`, which a Pathfinder export
  never has;
- feats as `[name, choice, type, level]`, with the types Ancestry, Class,
  General, Skill and Awarded Feat;
- a `grade` on each weapon (null for a fist);
- `money` with `cp`, `sp`, `gp` and `pp`, all 0 for that character.

A draft manifest (the `pathbuilder-2e` mapping with the sheet, `detect` and
money changed) was run against that export with Grimoire's own
`backend/addons/importer.py`. It detected the file, rejected the same file
with `computers` and `piloting` removed, and produced the fields this spec
lists, Piloting at expert included.

## Goals / Non-Goals

### Goals

- A Hephaistos 2E player gets their character onto the `starfinder-2e` sheet by
  uploading one file, with no admin involvement.
- The importer never claims a Pathfinder file.
- The sheet keeps computing everything it computes for a hand-made character.
- The importer is checked in CI by Grimoire's own validator and engine.

### Non-Goals

- Import by link. Hephaistos signs in through WorkOS and has no public link.
- Removing the choice prompt between `hephaistos-2e` and `pathbuilder-2e`.
  That needs `pathbuilder-2e`'s `detect` narrowed, which is upstream's call.
- Starships. Hephaistos 2E exports characters only.
- Reading a weapon's grade, upgrades or Starfinder weapon traits. The export
  has grade only, and the sheet has no column for it.

## Decisions

### Follow `pathbuilder-2e`'s mapping

**Choice**: Copy `pathbuilder-2e`'s field mapping and change only what the
Starfinder sheet needs.
**Rationale**: 37 of the 41 fields that importer fills have the same names on
`starfinder-2e`, the format is the same, and that mapping is already tested
upstream. Following it keeps the two importers easy to compare.
**Alternatives considered**:
- Writing the mapping from scratch: more review for the same result.

### Recognise the file by both Starfinder skills

**Choice**: `detect` holds `$.build.abilities` and
`$.build[?(@.computers >= 0 && @.piloting >= 0)]`.
**Rationale**: Every `detect` path must select a truthy value, and Grimoire
treats 0 as absent. `$.build.proficiencies.computers` would therefore miss an
untrained character. The filter selects the `proficiencies` object, which is
truthy, whenever both keys exist, whatever their rank.
**Alternatives considered**:
- `$.build.proficiencies.computers`: misses a character untrained in Computers.
- A weapon's `grade`: absent for a character with no weapons.

### Leave `pathbuilder-2e` alone

**Choice**: Accept that Grimoire offers both importers for a Hephaistos file,
and say in the descriptions and README which one to pick.
**Rationale**: This fork adds Starfinder 2E and doesn't change upstream add-ons
it doesn't need to (ADR-0001).
**Alternatives considered**:
- Narrowing `pathbuilder-2e`'s `detect` to exclude files with `computers`:
  removes the prompt, but changes an upstream importer.

### Credits left for the player until confirmed

**Choice**: Map none of `money`'s four coins, and leave `credits` unmapped
until an export holding credits shows where Hephaistos records them.
**Rationale**: The one export read has every coin at 0, so it cannot show
which key holds credits. A guessed key could import the wrong number with no
warning. The coin fields themselves don't exist on the sheet, and Grimoire's
validator fails an importer that names them.
**Alternatives considered**:
- Map `credits` from `money.gp` now: likely, but unverified.

### Leave derived values and class features to the sheet

**Choice**: Import no hit points, AC parts, speed, weapon or armour
proficiencies, and no `specials`.
**Rationale**: The sheet computes hit points from ancestry, class,
Constitution and level, AC proficiency from the class and armour category, and
speed and size from the ancestry. An imported value would freeze the field, as
the importer guide warns. `specials` are class features, which the sheet's
class pick grants.
**Alternatives considered**:
- Import `acTotal` and hit points: the sheet would stop following level-ups.
- Import `specials` into `features`: may list a feature twice when the class
  pick also grants it.

### Test against Grimoire's engine, skipping without it

**Choice**: A test in `scripts/tests/` loads Grimoire's importer engine and
runs the manifest against a hand-built fixture. It skips when Grimoire's
backend can't be imported. The `grimoire-contract` job runs it with Grimoire
checked out.
**Rationale**: Grimoire's `test_bundled_importers.py` only checks that the
manifest loads and that its fields exist on the sheet. It can't check that
`detect` accepts Starfinder files and rejects Pathfinder ones, which is the
decision this importer rests on. Grimoire's own fixture tests live in
Grimoire's repository, which this fork can't add to. A JSONPath evaluator of
our own could drift from Grimoire's, so the test uses Grimoire's.
**Alternatives considered**:
- Fixture-shape checks only: they can't prove `detect` works.
- No test beyond the contract job: leaves the reason for the importer unchecked.

## Architecture

```mermaid
flowchart TD
    H["Hephaistos 2E<br/>menu → download JSON"] --> F["export.json<br/>{success, build}"]
    F -->|upload| D{"detect"}
    D -->|"$.build.abilities"| D2{"computers & piloting<br/>in proficiencies?"}
    D2 -->|no| PF["not Hephaistos<br/>(pathbuilder-2e only)"]
    D2 -->|yes| M["hephaistos-2e mapping"]
    M --> I["identity<br/>name, level, xp, ancestry,<br/>heritage, background, class,<br/>deity, size"]
    M --> A["abilities<br/>scores → modifiers,<br/>key ability"]
    M --> R["ranks<br/>saves, perception, class DC,<br/>skills by rank, lores"]
    M --> C["choices<br/>feats (not Heritage), spells,<br/>tradition, focus, languages"]
    M --> S["strikes and equipment<br/>name, bonus, damage; name, qty"]
    I & A & R & C & S --> SH["starfinder-2e sheet"]
    SH --> X["sheet computes HP, AC, speed,<br/>totals, class features"]
```

The test runs the same manifest through the same engine:

```mermaid
flowchart LR
    FX["hand-built fixture"] --> T["scripts/tests test"]
    Y["hephaistos-2e.yml"] --> T
    GB["Grimoire backend<br/>(grimoire-contract job)"] --> T
    T --> C1["detect: accepts, accepts untrained,<br/>rejects without computers/piloting"]
    T --> C2["map_document: fields match fixture"]
```

## Risks / Trade-offs

- **Undocumented format** → a Hephaistos update could rename keys. A missing
  key imports nothing rather than failing, so the import quietly shrinks. The
  fixture pins the expected shape, and a player's report is the likely first
  signal.
- **Two importers offered** → a player who picks "Pathbuilder 2e" gets the
  character on the Pathfinder sheet. Both descriptions and the README say which
  to pick.
- **Skills from a mixed object** → `proficiencies` mixes skills with saves,
  armour and weapon groups. Grimoire drops names that aren't skill options, so
  this relies on Grimoire's option filtering, as `pathbuilder-2e` does.
- **Content names** → feats, spells, ancestry, heritage, background and class
  are matched by name against the installed content packs. A name spelled
  differently in Hephaistos than in `sf2e-player-core` won't link to its
  entry.
- **CI step** → running the test in `grimoire-contract` adds one step to that
  job. It runs only this importer's test and sets no policy for other add-ons.

## Migration Plan

None. The importer is new, and nothing else changes. `build_index.py`
regenerates the root `index.json`, which is committed with it.

## Open Questions

- **Credits.** Which key holds a character's credits? An export of a character
  with credits will show it. Until then `credits` is left for the player.
- **Specials.** Should `specials` (class features such as Bombard) be imported
  into `features`? This spec leaves them to the class pick.

## Clarification Log

1. **Graph edges** → `implements: [ADR-0001]` and `requires: [SPEC-0003]`,
   from the qmd search of specs and ADRs.
2. **Credits** → left for the player until an export shows the key, not mapped
   from a guessed coin field.
3. **Testing** → Grimoire's engine on a hand-built fixture, skipping without
   Grimoire; never a real player's export.
4. **`specials`, weapon and armour proficiencies** → left to the sheet, as
   `pathbuilder-2e` does.
5. **CI step** → the importer test runs as one more step in the existing
   `grimoire-contract` job, as the Tests requirement says. It adds no workflow
   run, only a step to a job that already runs.
