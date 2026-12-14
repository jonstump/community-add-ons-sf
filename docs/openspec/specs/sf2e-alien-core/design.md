# Design: Starfinder Alien Core Content Pack

## Context

[ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md)
brings the GM-side books in as read-only Compendium reference packs. Its third
step is creatures: "as a `creature` type. Each book gets its own pack
(`pf2e-monster-core` and so on), as the player packs do." Statblocks are
reference text, not a rules engine - the Compendium records a creature's
numbers and abilities and does the arithmetic, it does not roll or apply it
(SPEC-0001 "Record and Arithmetic, Not Procedure").

[SPEC-0011](../sf2e-gm-core/spec.md) added the GM-side pack `sf2e-gm-core` and
with it the `item` and `hazard` reference types. It established that
*Starfinder Alien Core* feeds that pack: the system's only ORC hazards sit in
Foundry's `alien-core-bestiary` directory under the "Starfinder Alien Core"
title, alongside the book's 243 creature `npc` documents.

[SPEC-0003](../starfinder-2e/spec.md) already generalised
`scripts/foundry-pf2e/import_pf2e.py`: it takes a system and a map of books to
packs, claims ids for every book in one shared namespace, filters Reserved
Material through a `Reserved` class, and merges the rows of books that share a
pack id per kind before writing.

A build on 2026-12-14, against a local Foundry sparse checkout (commit
`6b1bc5fd0`), showed:

- the bestiary holds **243 `npc` documents and 4 hazards**, all published under
  "Starfinder Alien Core" and all ORC;
- a creature keeps its publication at `system.details.publication` (its
  `system.publication` is null), its level and languages under `system.details`,
  and its Strikes, actions and spells in the top-level `items` array - 2,213 of
  those items carry a description of their own;
- `system.abilities` carries modifiers only, never score values;
- 9 creatures carry no public notes at all, and none carries a blurb;
- the denylist, seeded from the four earlier books, did not yet know this
  book's setting names (Aballon, Jinsul, Ukulam, Elindrae, the Dominion of the
  Black).

## Goals / Non-Goals

### Goals

- The book's creatures readable in the Starfinder Compendium, with the sheet
  unchanged.
- No change to any id or byte in the four earlier packs' existing files.
- A pack that upstream can review as plainly as `sf2e-galactic-ancestries`.

### Non-Goals

- Changes to the `starfinder-2e` sheet, its content types or its layouts.
- A rules engine for statblocks: no rolling, no applying, no automation.
- The Pathfinder GM Core pack and its bestiary, sequenced separately.
- Linking creatures to the spells or items they carry. Cross-references stay
  text, as in the core packs.

## Decisions

### Alien Core feeds two packs, and `creature_packs` routes the creatures

**Choice**: the converter's `sf2e` configuration gains a `creature_packs` map
claiming `"Starfinder Alien Core": "sf2e-alien-core"`. When a book's title
appears in it, the book is built once, its creature rows are routed to that
pack, and every other kind keeps feeding the book's own pack. The creature pack
is appended after the packs the books already feed.

**Rationale**: the acceptance criterion is that `sf2e-gm-core`'s existing files
stay byte-identical, and they are the merge of Absalom Station's gear and feats
with Alien Core's - so Alien Core must keep feeding `sf2e-gm-core`. But ADR-0007
gives each book's creatures a pack of their own. Remapping the whole book to
`sf2e-alien-core` would orphan the hazards and change `sf2e-gm-core`; building
the book twice would suffix every duplicated id. Routing one kind to a second
pack keeps both true: one build, one id namespace, `sf2e-alien-core` appended
after `sf2e-gm-core`.

**Alternatives considered**:

- Remapping "Starfinder Alien Core" to `sf2e-alien-core` outright: `sf2e-gm-core`
  would lose its `hazard.json` and every Alien Core item, breaking the
  byte-identity gate.
- Listing the book twice in `books`: a dict cannot hold a title twice, and two
  builds of one book would suffix every id the first build claimed.
- Letting the creature rows stay in `sf2e-gm-core` and giving `sf2e-alien-core`
  only the hazards: this would split the book against ADR-0007's "each book gets
  its own pack" and duplicate the bestiary across two packs.

### The creature builder reads the `npc` shape

**Choice**: the builder reads publication from `system.details.publication`
(via the loader's existing fallback), level and languages from `system.details`,
the statblock numbers from `system.attributes`, `system.saves`,
`system.perception`, `system.skills` and `system.abilities`, and folds the
creature's own `items` - its Strikes, actions and spells - into the description,
each under its name, the way the hazard builder folds a hazard's reactions into
its routine.

**Rationale**: a Foundry `npc` spreads its statblock across those fields, and
its `items` array is where the book prints the creature's actions. Folding them
into the description keeps one textarea readable end to end, as the book reads.

**Alternatives considered**:

- One field per item: 2,213 sub-items across 243 creatures would need either a
  relational link the format does not have or a dozen parallel arrays.
- Skipping spells: a creature without its spells is half a statblock, and the
  book prints them under the entry.

### A creature's empty prose falls back to its numbers

**Choice**: a creature whose public notes come out empty is described by its
level, size and traits ("A level 9 Large creature; traits: …"), the way the item
builder describes a battery by its type. Every kept entry carries a description.

**Rationale**: 9 of the 243 creatures carry no public notes at all, and a kept
entry with nothing in it is an error the build stops on.

### Abilities are modifiers, because Foundry stores only modifiers

**Choice**: the entry carries `str_mod` through `cha_mod` as numbers, not score
values.

**Rationale**: `system.abilities` holds `mod` only; a score would have to be
inferred (mod + 10), which is arithmetic the data does not state. The modifier
is what the sheet's checks use anyway.

### The denylist additions must not touch the earlier packs

**Choice**: setting terms found while reviewing the creature text may be added
to `reserved/sf2e.txt` only if the four earlier packs stay byte-identical.

**Rationale**: it keeps this PR to one concern and keeps the regression gate
meaningful. The terms the review added — Aballon, Jinsul, Ukulam, Elindrae, the
Dominion of the Black — appear in the new pack's text; the earlier packs
regenerate byte-identical, because none of the terms occurs in any of their
files. *Eox* was left out of the denylist for that reason: it occurs in
`sf2e-tech-core`'s text, so adding it would scrub that pack's sentences and
break its byte-identity.

**Alternatives considered**:

- Folding the earlier packs' regenerated diffs into this PR: this would muddy a
  one-concern change and make the regression gate meaningless.

## Architecture

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant C as import_pf2e.py --system sf2e
    participant F as Foundry checkout (6b1bc5fd0)
    participant P1 as sf2e-player-core
    participant P2 as sf2e-tech-core
    participant P3 as sf2e-galactic-ancestries
    participant P4 as sf2e-gm-core
    participant P5 as sf2e-alien-core
    participant B as build_index.py
    M->>C: run (no --book)
    C->>F: read packs/sf2e/* (ORC, Player Core)
    C->>C: claim ids (plain slugs)
    C->>F: read packs/sf2e/* (ORC, Tech Core)
    C->>C: claim ids (suffix on clash)
    C->>F: read packs/sf2e/* (ORC, Galactic Ancestries)
    C->>C: claim ids (suffix on clash)
    C->>F: read packs/sf2e/* (ORC, Absalom Station)
    C->>C: claim ids (suffix on clash)
    C->>F: read packs/sf2e/* (ORC, Alien Core: npcs + hazards)
    C->>C: claim ids (suffix on clash)
    C->>P1: rewrite content files (existing must be byte-identical)
    C->>P2: rewrite content files (existing must be byte-identical)
    C->>P3: rewrite content files (existing must be byte-identical)
    C->>P4: merge Absalom Station + Alien Core, write six content files
    C->>P5: write creature.json from Alien Core's npcs
    M->>B: build indexes
    B->>B: ids unique within each content file
    B-->>M: index.json + digests
```

## Risks / Trade-offs

- **A Foundry update restats a creature or adds one, and some new name clashes
  with an earlier pack.** → The new entry takes a suffix, and the earlier packs
  are unaffected. Ids already published stay put unless Foundry renames the
  creature.
- **The bestiary mixes `npc` documents and hazards under one title.** → The
  loader's `doc_type` keeps each kind to its own documents, so the 4 hazards
  feed `sf2e-gm-core` and the 243 npcs feed `sf2e-alien-core` without overlap.
- **Setting names that the denylist misses.** → A manual review before
  publication, with additions gated on the four earlier packs staying
  byte-identical. The README lists every drop so a reviewer can check them.
- **Creature prose is long - public notes plus every action and spell.** → The
  largest file, `creature.json` at 194 entries, stays well within SPEC-0002's
  32 MiB and 20,000-entry limits.
- **The attribution depends on the owner's copy.** → The README records the
  source page and date. A reviewer can check it against any copy of the book.

## Migration Plan

`sf2e-alien-core` is new, so there is nothing to migrate for it. The four
earlier packs are regenerated but their existing files must be byte-identical;
`sf2e-alien-core` gains one content file. If an existing file is not
byte-identical, the change stops there. The rollback is to remove the pack
directory, the `creature_packs` and `creature_directory` config, and the denylist
additions, and rebuild the indexes.

## Open Questions

- Should a future Pathfinder bestiary step reuse this pack's field names? The
  sheet wins a clash, so a Pathfinder creature pack would need names the
  `pathfinder-2e` sheet does not declare; that spec decides.
- Should spells a creature knows become links once packs can link? Cross-pack
  links do not exist yet; until they do, the spell text rides in the
  description.

## Clarification Log

1. **Which Foundry documents are the creatures?** → The 243 `npc` documents in
   `packs/sf2e/alien-core-bestiary`, all published under "Starfinder Alien
   Core" under ORC; the directory's 4 hazards keep feeding `sf2e-gm-core`.
2. **Graph edges:** → `implements: [ADR-0007]`, `requires: [SPEC-0003]`.
3. **Numbering:** SPEC-0011 is taken by the Starfinder GM Core pack, so this is
   SPEC-0012.
4. **One book, two packs:** → the book is built once; `creature_packs` routes
   its creature rows to `sf2e-alien-core` while every other kind keeps feeding
   `sf2e-gm-core`, appended after it, in the one shared id namespace.