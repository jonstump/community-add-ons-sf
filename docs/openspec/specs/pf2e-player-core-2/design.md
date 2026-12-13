# Design: Pathfinder Player Core 2 Content Pack

## Context

[ADR-0005](../../../adrs/ADR-0005-pathfinder-2e-content-packs-per-orc-rulebook.md)
adds one content pack per player-facing ORC rulebook for the upstream
`pathfinder-2e` sheet, starting with *Player Core 2*. The owner needs it to
store a character.

[SPEC-0003](../starfinder-2e/spec.md) already generalised
`scripts/foundry-pf2e/import_pf2e.py`:

- it takes a system and a map of books to packs;
- it claims ids for every book in one shared namespace;
- it filters Reserved Material through a `Reserved` class built from each game's term files.

The build no longer checks ids across packs: upstream commit `157ed46`, synced
in PR 82, dropped that check, because Grimoire keys an entry by pack, content
type and id.

The Starfinder packs proved the multi-book path. For Pathfinder, the map has
so far held only Player Core.

A dry run on 2026-12-13, with the converter synced from upstream, against a
local Foundry sparse checkout (commit `6b1bc5fd0`) built Player Core 2 with no
code change beyond the books map:

- 1,416 entries;
- four entries left out as Reserved Material (Boneyard's Call, Duskwalker
  Lore, Stormtossed Tengu, Astral Projection);
- 11 type-suffixed ids from name clashes with Player Core, with no Player
  Core id changed.

It also found one defect. With no tradition configured, the Sorcerer's class
description falls back to the PF2E default "your patron's", which is the
Witch's wording.

## Goals / Non-Goals

### Goals

- Player Core 2 content pickable on the `pathfinder-2e` sheet, unchanged.
- No change to any id or byte in `pf2e-player-core`.
- A pack that upstream can review as plainly as `pf2e-player-core`.

### Non-Goals

- Changes to the `pathfinder-2e` sheet, its content types or its layouts.
- Any other book. Each one is its own spec under ADR-0005.
- Linking entries across packs, such as a Player Core 2 archetype's
  prerequisite feat as a reference. Prerequisites stay text, as in Player
  Core.
- Equipment.

## Decisions

### Append the book; never insert it

**Choice**: "Pathfinder Player Core 2" goes after "Pathfinder Player Core" in
the `books` map, and all books build in one run.

**Rationale**: `claim()` gives the plain slug to whichever book reaches a name
first. If Player Core comes first, its ids never change, and the clashes from
Player Core 2 take a type suffix. The order of the map is therefore part of
the id contract.

**Alternatives considered**:

- Per-pack id namespaces: these allow the same id in two packs for one sheet,
  which the build forbids, because a character's reference would be
  ambiguous.
- Prefixing every Player Core 2 id (`pc2-…`): stable, but it breaks the
  convention that ids are name slugs, and it differs from the Starfinder
  packs.

### Warn on `--book` rather than forbid it

**Choice**: `--book` keeps working for local inspection, but prints a
warning that its ids may differ from a combined build.

**Rationale**: Building one book is useful while developing. The risk is
committing its output. The byte-identical gate would expose a shifted id in
Player Core; nothing automated would catch one in Player Core 2, so the
warning and review of the diff carry that. A warning costs nothing and keeps the Starfinder
workflow unchanged.

**Alternatives considered**:

- Removing `--book`: this changes SPEC-0003's documented interface for no
  gain.
- Seeding `--book` runs with the earlier books' ids: correct, but more code
  than the risk justifies.

### Per-class tradition fallback

**Choice**: The tradition configuration allows a fallback phrase per class.
The Sorcerer gets "your bloodline's", and the Witch keeps "your patron's".
Oracle and Champion are fixed at Divine.

**Rationale**: It fixes the Sorcerer's description without changing a byte
of the Witch's entry in `pf2e-player-core`. A single PF2E-wide fallback
cannot be right for both classes.

**Alternatives considered**:

- Changing the system fallback to a neutral "your chosen": this alters the
  Witch's text in Player Core and breaks the regression gate.

### Attribution copied from the owner's book

**Choice**: Player Core 2's copyright line, designers and authors are copied
from the ORC notice in the owner's copy of the book.

**Rationale**: The ORC License requires the Licensed Material's attribution as
printed. Paizo's product page refused automated fetching, and Foundry does not
store attribution. The book is the primary source, as it was for
`pf2e-player-core`.

### Denylist additions must not touch Player Core

**Choice**: Setting terms found while reviewing Player Core 2 may be added to
`reserved/pf2e.txt` only if `pf2e-player-core` stays byte-identical.
Otherwise the addition is its own change to that pack.

**Rationale**: It keeps this PR to one concern, which upstream asked for, and
keeps the regression gate meaningful.

## Architecture

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant C as import_pf2e.py --system pf2e
    participant F as Foundry checkout (6b1bc5fd0)
    participant P1 as pf2e-player-core
    participant P2 as pf2e-player-core-2
    participant B as build_index.py
    M->>C: run (no --book)
    C->>F: read packs/pf2e/* (ORC, Player Core)
    C->>C: claim ids (plain slugs)
    C->>F: read packs/pf2e/* (ORC, Player Core 2)
    C->>C: claim ids (suffix on clash)
    C->>P1: rewrite content files (must be byte-identical)
    C->>P2: write content files
    M->>B: build indexes
    B->>B: ids unique within each content file
    B-->>M: index.json + digests
```

## Risks / Trade-offs

- **A Foundry update changes Player Core 2's text or adds items, and some new
  name clashes with Player Core.** → The new item takes a suffix, and Player
  Core is unaffected. Ids already in Player Core 2 stay put unless Foundry
  renames the item.
- **A later book is inserted before Player Core 2 in the map.** → ADR-0005 and
  the README require appending. The byte-identical gate and the review of the
  regenerated diff would show shifted ids.
- **Setting names that the denylist misses** (Player Core 2 deities, ancestry
  homelands). → A manual review before publication, with additions gated on
  Player Core staying byte-identical.
- **The Champion counts as a spellcaster.** → Its focus (devotion) spells are
  divine, so showing the Spells tab with a Divine tradition matches the book.
- **The attribution depends on the owner's copy.** → The README records the
  source and date. A reviewer can check it against any copy of the book.

## Migration Plan

New pack, so there is nothing to migrate. `pf2e-player-core` is regenerated
but must be byte-identical. If it is not, the change stops there. The
rollback is to remove the pack directory and the `books` entry, and rebuild
the indexes.

## Open Questions

- Do any Player Core 2 features or feats need a property the
  `pathfinder-2e` sheet does not declare, such as the Alchemist's versatile
  vials or the Champion's cause? The dry run produced only declared
  properties. The owner's character build will confirm it.
- Should the three Versatile heritages, which belong to no ancestry, be
  checked against the sheet's mismatch warning, as for Player Core's
  Versatile heritages?
- Should the per-class tradition fallback also cover a future Pathfinder
  class with a subclass-chosen tradition, or stay a two-entry table until one
  appears?

## Clarification Log

1. **Attribution source:** Paizo's page blocked fetching, and Foundry has no
   credits. → *Copied from the owner's copy of the book.*
2. **Graph edges:** → *`implements: [ADR-0005]`, `requires: [SPEC-0003]`.*
3. **Numbering:** SPEC-0008 is taken by the open PR for the Forged in the Dark
   sheet, so this is SPEC-0009.
