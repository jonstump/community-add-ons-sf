# Design: Starfinder 2E Character Sheet and Content Packs

## Context

The goal of this fork is Starfinder 2E support in Grimoire's community
catalogue. [SPEC-0003](spec.md) specifies it on top of
[SPEC-0001](../character-sheet-format/spec.md) (sheet format) and
[SPEC-0002](../content-packs/spec.md) (packs and converters).

Facts established before drafting, from a sparse checkout of
`foundryvtt/pf2e` at commit `6b1bc5fd` (2026-12-02):

- Starfinder content is in the **same repository** as Pathfinder's, under
  `packs/sf2e/`, with the same folder names (`ancestries`, `heritages`,
  `backgrounds`, `classes`, `class-features`, `feats`, `spells`,
  `ancestry-features`, `equipment`, ...). There is no separate SF2E Foundry
  repository.
- Every item records `system.publication` `{title, license}`. All Starfinder
  books are ORC; content spans *Player Core*, *Tech Core*, *Galactic
  Ancestries*, *Galaxy Guide*, adventure paths and Society scenarios.
- **Mechanic and Technomancer are *Tech Core* classes**; *Player Core* has six.
  Hence two packs.
- No item in either book references an item in the other, and no entry names
  collide between them once slugged, so the packs can be generated
  independently with no id conflicts today.
- Skills: PF2E's sixteen plus Computers and Piloting.
- Classes: key attribute is single except Witchwarper (Charisma or
  Intelligence). Mystic and Witchwarper take their tradition from a level-1
  subclass feature (connections: divine, primal, occult; paradoxes: arcane,
  occult) - the same shape as PF2E's Witch, which `import_pf2e.py` already
  handles with an empty tradition. Technomancer is always arcane, but
  Foundry's class data does not say so, so the converter's sf2e tradition map
  supplies it (as `TRADITIONS` does for Wizard).
- Weapons carry `range`, `reload`, `ammo.capacity`, `expend` and `usage`;
  prices are stored in Foundry's `sp` denomination, which Starfinder uses for
  credits.
- 15 *Player Core* entries are named with setting terms; "Drift" alone appears
  39 times in descriptions.
- Pathbuilder's Starfinder export is unconfirmed; Hephaistos 2E is a possible
  import source.

`pathfinder-2e` is the model: 87 fields, 38 computed values, seven content
types, a 4-tab desktop and 8-tab phone layout. `import_pf2e.py` differs by game
in five places (as first written): the `packs/pf2e` path, `BOOK`, `TRADITIONS`, the `RESERVED`
regex and the output pack directory (plus the skill list).

## Goals / Non-Goals

### Goals

- A `starfinder-2e` sheet a Starfinder table can use at once, with or without
  content installed.
- All eight core classes pickable, from two one-book ORC packs.
- One converter for both Pathfinder and Starfinder, with PF2E output proven
  unchanged.

### Non-Goals

- An equipment catalog (weapons, armor, gear as content types): v1 keeps them
  as player-filled lists, like PF2E. A later spec.
- A character importer (Pathbuilder, Hephaistos): a later spec once an export
  format is confirmed.
- Starships, vehicles, and books beyond *Player Core* and *Tech Core*.
- Letting the SF2E sheet pick from Pathfinder packs, although the games are
  designed to be compatible. A pack binds to one sheet by `schema_id`
  (SPEC-0002), so this needs its own design.

## Decisions

### A separate `starfinder-2e` sheet, adapted from `pathfinder-2e`

**Choice**: A new sheet id, starting from a copy of the PF2E sheet and
adapting skills, money, strikes, labels and layouts.
**Rationale**: Sheet ids are permanent and characters are stored against them.
A separate sheet keeps PF2E characters untouched, gives each game its own
version history, and avoids Starfinder-only fields on Pathfinder characters.
**Alternatives considered**:
- Extending `pathfinder-2e`: one sheet to maintain, but adds fields to every
  PF2E character and couples two games' releases.

### Same property names as the PF2E content types

**Choice**: SF2E content types keep PF2E's property names (`hp_per_level`,
`trained_skills`, `feature_ids`, `tradition`, ...).
**Rationale**: The generalized converter emits one shape for both systems, the
`on_pick` rules and validators carry over unchanged, and a future importer can
share mappings across both sheets.

### Two one-book packs

**Choice**: `sf2e-player-core` and `sf2e-tech-core`.
**Rationale**: SPEC-0002 says a pack SHOULD take one book; each book carries
its own ORC attribution. Splitting keeps attribution exact while still giving
all eight classes.
**Alternatives considered**:
- *Player Core* only: two classes missing, which players will notice at once.
- One combined pack: simpler install, but mixes two attributions in one
  `_meta.json`.

### Ids unique across packs sharing a sheet

**Choice**: One id namespace for both SF2E packs in the converter, plus a build
check across packs with the same `schema_id`.
**Rationale**: Both packs will normally be installed together for the one
sheet; an id appearing in both would make a stored reference ambiguous. The
check is cheap and generalizes to any game with several packs.

**Superseded in part (2026-12-13)**: Upstream commit `157ed46` dropped the build
check. Grimoire keys an entry by pack, content type and id, so the same id in two
packs is not ambiguous, and the check made valid homebrew packs fail. The
converter keeps its one namespace per run.

### Follow the PF2E pack on setting material

**Choice**: Drop entries named after reserved setting material, strip
sentences naming it, and list dropped entries in each README. *(Since upstream
PR 46: a sentence that states a rule loses only the phrase naming the setting;
an entry whose rule the setting scopes is left out instead.)* The Starfinder
denylist is taken from the books' Reserved Material notice.
**Rationale**: It matches the existing pack's conservative reading, and
`allow_freeform` on every catalog field means a player can still add a dropped
feat by hand.
**Alternatives considered**:
- Keeping game-mechanic terms like the Drift as rules: keeps more content, but
  requires a term-by-term legal reading the project has not made for PF2E
  either.
**Consequence**: Witchwarper loses the Gap Influenced paradox from the catalog,
and Drift feats are freeform-only.

### Generalize the Foundry converter instead of forking it

**Choice**: `import_pf2e.py` takes `--system` and `--book`; per-game settings
(skills, traditions, denylist, output directory) move to configuration, each
denylist to a data file. It stays in `scripts/foundry-pf2e/`, named after its
upstream repository.
**Rationale**: The HTML and macro conversion, colour-text trimming and id
collision handling are the bulk of the converter and identical for both
games; two copies would drift. The byte-identical PF2E regeneration gate makes
the refactor safe to review.
**Alternatives considered**:
- Forking into `scripts/foundry-sf2e/`: zero risk to PF2E, at the cost of
  duplicated, diverging logic.

## Architecture

```mermaid
flowchart LR
    subgraph upstream["foundryvtt/pf2e checkout (sparse)"]
        P1["packs/pf2e/*"]
        P2["packs/sf2e/*"]
    end
    subgraph conv["scripts/foundry-pf2e/"]
        C["import_pf2e.py --system --book<br/>book + ORC filter, denylist,<br/>markup → text, shared id namespace"]
        D1["pf2e settings<br/>skills, traditions, denylist"]
        D2["sf2e settings<br/>18 skills, traditions, denylist"]
        D1 --> C
        D2 --> C
    end
    P1 --> C
    P2 --> C
    C --> K1["content-packs/pf2e-player-core<br/>(byte-identical gate)"]
    C --> K2["content-packs/sf2e-player-core"]
    C --> K3["content-packs/sf2e-tech-core"]
    S["character-sheets/starfinder-2e<br/>.json .html .css .mobile.*"]
    K2 -. schema_id .-> S
    K3 -. schema_id .-> S
    B["build_index.py<br/>ids unique per file"]
    K2 --> B
    K3 --> B
    S --> B
```

Rollout order, which matters because the converter refactor must be proven
before the new packs depend on it:

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant C as Converter
    participant B as build_index.py
    M->>C: Run current import_pf2e.py on checkout X, save output
    M->>C: Generalize; run --system pf2e on checkout X
    C-->>M: pf2e-player-core byte-identical (gate)
    M->>M: Build starfinder-2e sheet (fields, computed, layouts)
    M->>C: Run --system sf2e for Player Core and Tech Core
    C-->>M: sf2e-player-core, sf2e-tech-core + dropped-entry lists
    M->>B: build_index.py
    B-->>M: indexes written; ids unique per file
```

## Risks / Trade-offs

- **The refactor could change PF2E output** → the byte-identical gate on one
  checkout; refactor and SF2E content land as separate commits.
- **Foundry's data changes between releases** (folders, field names) → record
  the upstream commit in the pack READMEs; regeneration is reviewed by diff.
- **The denylist is a judgment against the book's notice** → its source is
  recorded and dropped entries listed, so a reviewer can check both directions.
- **Drift content loss surprises players** → README lists what is omitted;
  freeform entries cover it.
- **Spell lists without traditions** (49 of 154 *Player Core* spells record
  none, likely class-specific) → keep the `traditions` property empty rather
  than guessing.
- **Unverified game details** (e.g. whether Starfinder uses currencies beyond
  credits) → v1 records credits only; see Open Questions.

## Migration Plan

Greenfield for Starfinder. The converter refactor is the only change to
existing behaviour:

1. Land SPEC-0002's build checks (pack-wide ids, declared content), plus the
   cross-pack id check.
2. Generalize `import_pf2e.py`; prove the PF2E gate; update the
   `pf2e-player-core` README commands if the invocation changes.
3. Add the `starfinder-2e` sheet.
4. Generate and add both SF2E packs and their READMEs.
5. Rebuild the indexes and update the README tables.

Rollback: remove the sheet and pack directories and rebuild the indexes. The
converter refactor can stay, since it is proven output-neutral for PF2E.

## Open Questions

- Does Starfinder 2E use any currency besides credits that a character
  tracks? If so, add a field in a minor version.
- Which builder's export should the first SF2E importer read (Pathbuilder if
  it gains Starfinder, or Hephaistos 2E)?
- Should a later spec let `starfinder-2e` characters pick from Pathfinder
  packs?

## Clarification Log

Grilling per `shared-patterns.md § "Grill-First Interrogation Pattern"`, two
rounds.

Round 1:

1. **Books** - *Player Core* only, two packs, or one combined? → *Two one-book
   packs (Player Core + Tech Core)*, so all eight classes are available.
2. **Sheet** - new sheet or extend `pathfinder-2e`? → *New `starfinder-2e`
   sheet.*
3. **Equipment** - catalog in v1? → *No; typed lists like PF2E*, catalog later.
4. **Importer** - in this spec? → *No; later*, once a source is confirmed.

Round 2 (depended on round 1):

5. **Setting-named entries** (Drift feats, Gap Influenced, ...) → *Follow
   PF2E: drop them.*
6. **Converter** - generalize or fork `import_pf2e.py`? → *Generalize*, with a
   byte-identical PF2E gate.

Resolved after planning:

7. **Technomancer tradition** (was an open question) → *Always arcane*; set in
   the converter's tradition map, since Foundry's data does not record it.

Call graphs were not generated (SPEC-0001/0002 round: "No"; the SF2E work is
mostly data and a single script).
