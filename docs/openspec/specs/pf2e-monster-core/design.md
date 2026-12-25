# Design: Pathfinder Monster Core Content Pack

## Context

[ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md)'s
third step is creatures, "as a `creature` type. Each book gets its own pack
(`pf2e-monster-core` and so on)". [SPEC-0012](../sf2e-alien-core/spec.md) built
the `creature` type and builder for Starfinder's *Alien Core*, and left open
whether Pathfinder would reuse its field names.
[SPEC-0013](../pf2e-gm-core/spec.md) moved the `pf2e` packs to Foundry commit
`312d70f` and added the `item` and `hazard` types to Pathfinder.

A survey of the checkout at `312d70f` found, under "Pathfinder Monster Core":

- 492 `npc` documents in `pathfinder-monster-core`, the book's own directory;
- 5 more `npc` copies in two adventure bestiaries;
- 5 equipment documents (one OGL), 3 spells;
- 104 ability-glossary actions and 73 effects, which Foundry copies onto
  creatures or uses for automation;
- no creature name shared with *Monster Core 2*, and five shared with earlier
  PF2E entries of another type.

## Goals / Non-Goals

### Goals

- *Monster Core*'s creatures readable in the Pathfinder Compendium, with the
  sheet unchanged.
- The same `creature` type in both systems.
- No change to any byte in the three earlier PF2E packs.

### Non-Goals

- A rules engine for statblocks: no rolling, no applying.
- A `creature` type on the `pathfinder-2e` sheet.
- Linking creatures to spells or items in other packs.
- *Monster Core 2* and *NPC Core*.

## Decisions

### One book, one pack — including its few items and spells

**Choice**: the book maps to `pf2e-monster-core` in `books`, so its creatures,
items and spells all land there. No `creature_packs` routing.

**Rationale**: ADR-0007's rule is one book per pack. Alien Core needed routing
only because its hazards already fed `sf2e-gm-core`; nothing of *Monster Core*
has been published anywhere yet.

**Alternatives considered**:

- Creatures only, dropping the items and spells: loses rules text for no gain,
  and needs code to suppress two kinds.
- Sending the items to `pf2e-gm-core`: splits a book across two packs and would
  change `pf2e-gm-core`'s files.

### Read creatures from the book's own directory only

**Choice**: `creature_directories` lists `pathfinder-monster-core`; adventure
bestiaries are not read even when a document carries the book's title.

**Rationale**: those five documents are adventure copies, often adjusted. Reading
them would duplicate names and suffix ids against the book's own creatures.

### `creature_directory` becomes a list

**Choice**: the converter reads `creature_directories`, a list; a single string
still works and means a one-element list.

**Rationale**: Pathfinder keeps one directory per bestiary, and SPEC-0015 adds a
second. A list keeps both books in one config key; the string form keeps
Starfinder's config valid without an edit.

**Alternatives considered**:

- A per-book directory map: more precise, but the loader already filters by
  publication title, so a list is enough.

### Reuse SPEC-0012's `creature` fields verbatim

**Choice**: identical field names, types and sources.

**Rationale**: one builder, and the Compendium reads alike in both systems. The
`pathfinder-2e` sheet declares no `creature`, so nothing clashes. This closes
SPEC-0012's first open question.

## Architecture

```mermaid
flowchart LR
    subgraph F["Foundry checkout (312d70f)"]
        D1["packs/pf2e/pathfinder-monster-core<br/>492 npc"]
        D2["packs/pf2e/equipment, spells<br/>title = Monster Core, ORC"]
        D3["adventure bestiaries<br/>(copies, not read)"]
    end
    D1 & D2 --> C["import_pf2e.py --system pf2e<br/>books: PC, PC2, GM Core, Monster Core<br/>creature_directories list"]
    R["reserved/pf2e.txt"] --> C
    C -->|"byte-identical"| E["pf2e-player-core, -2, pf2e-gm-core"]
    C -->|"creature.json, item.json, spell.json"| MC["pf2e-monster-core (new)"]
    MC -->|"own content types"| CP["Grimoire Compendium<br/>(read-only, 1.12.0+)"]
    D3 -.-x C
```

## Risks / Trade-offs

- **Pathfinder statblocks differ from Starfinder's in ways the builder misses**
  (for example rituals, or elite/weak adjustments). → The reviewer reads a sample
  across levels; any field gap is fixed in the shared builder and must leave
  `sf2e-alien-core` byte-identical, or the gap is raised as its own change.
- **Setting-named creatures and languages.** → Denylist plus manual review;
  every drop listed.
- **`creature.json` is large.** → Measured in the PR; expected well under
  SPEC-0002's 32 MiB.
- **The list-form config touches Starfinder's code path.** → The Starfinder
  regression run is part of the gate.

## Migration Plan

`pf2e-monster-core` is new, and no earlier pack's bytes change. Rollback: remove
the pack, the books-map entry and the directory from the list, and rebuild the
indexes.

## Open Questions

- Should the bestiary family abilities (Foundry's glossary) become their own
  reference entries later, so a GM can look one up without a creature?

## Clarification Log

1. **Artifact:** ADR-0007 already decides this pack, so the request for an ADR
   became a spec.
2. **Stray kinds:** → the book's items and spells stay in its own pack.
3. **Foundry pin:** → `312d70f`, set by SPEC-0013.
4. **Edges:** → `implements: [ADR-0007]`, `requires: [SPEC-0009, SPEC-0011, SPEC-0012]`.
