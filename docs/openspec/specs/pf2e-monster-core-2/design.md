# Design: Pathfinder Monster Core 2 Content Pack

## Context

This is the second Pathfinder bestiary under
[ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md).
[SPEC-0014](../pf2e-monster-core/spec.md) set the pattern: one pack per book,
SPEC-0012's `creature` type reused verbatim, creatures read only from the
book's own directory, and `creature_directories` as a list.

A survey of the Foundry checkout at `312d70f` found, under "Pathfinder Monster
Core 2", 445 `npc` documents and one hazard (Sportlebore) in
`pathfinder-monster-core-2`, two items and two spells elsewhere, one adventure
copy of a creature, and no name shared with any earlier PF2E book.

The one new wrinkle is the hazard. Pathfinder's hazards otherwise live in
`hazards`, which the `pf2e` config names as its single `hazard_directory`.
Sportlebore lives in the bestiary directory instead.

## Goals / Non-Goals

### Goals

- *Monster Core 2*'s creatures, and its one hazard, readable in the Pathfinder
  Compendium, with the sheet unchanged.
- No change to any byte in the four earlier PF2E packs or any Starfinder pack.

### Non-Goals

- Anything SPEC-0014 rules out: a rules engine, sheet changes, cross-pack links.
- *NPC Core*.

## Decisions

### The book's hazard stays in the book's pack

**Choice**: Sportlebore becomes an entry of `pf2e-monster-core-2/hazard.json`.

**Rationale**: one book, one pack. Sending it to `pf2e-gm-core` would split the
book and change a published pack.

**Alternatives considered**:

- Leaving it out: it is a statted hazard the book prints, and the type to hold
  it already exists.
- Treating it as a creature: Foundry stats it as a `hazard`, and the `creature`
  builder reads the `npc` shape.

### The hazard directory becomes a list too

**Choice**: `hazard_directory` accepts a list, as `creature_directories` does;
the `pf2e` config lists `hazards` then `pathfinder-monster-core-2`.

**Rationale**: the loader already keeps each kind to its own document type and
filters by publication title, so reading one more directory picks up exactly
the one hazard. Order matters only for clashes, and there are none.

**Alternatives considered**:

- A special case for the one document: brittle, and the next bestiary with a
  hazard would need another.

## Architecture

```mermaid
flowchart LR
    subgraph F["Foundry checkout (312d70f)"]
        D1["packs/pf2e/pathfinder-monster-core-2<br/>445 npc + 1 hazard"]
        D2["packs/pf2e/equipment, spells<br/>title = Monster Core 2"]
        D0["packs/pf2e/hazards"]
    end
    D1 & D2 & D0 --> C["import_pf2e.py --system pf2e<br/>books: PC, PC2, GM Core, MC, MC2<br/>creature_directories + hazard directory lists"]
    C -->|"byte-identical"| E["pf2e-player-core, -2,<br/>pf2e-gm-core, pf2e-monster-core"]
    C -->|"creature, hazard, item, spell"| MC2["pf2e-monster-core-2 (new)"]
    MC2 --> CP["Grimoire Compendium<br/>(read-only, 1.12.0+)"]
```

## Risks / Trade-offs

- **The hazard-list change touches GM Core's and Starfinder's hazard path.** →
  `pf2e-gm-core/hazard.json` and every Starfinder pack are part of the
  byte-identical gate.
- **Setting-named creatures and languages.** → Denylist plus manual review;
  every drop listed.
- **Foundry later moves Sportlebore into `hazards`.** → The list still finds it;
  its id does not change.

## Migration Plan

`pf2e-monster-core-2` is new, and no earlier pack's bytes change. Rollback:
remove the pack, the books-map entry and the two directory-list additions, and
rebuild the indexes.

## Open Questions

- None currently beyond SPEC-0014's (family abilities as entries of their own).

## Clarification Log

1. **Artifact:** ADR-0007 already decides this pack, so the request for an ADR
   became a spec.
2. **Stray kinds:** → the book's items, spells and hazard stay in its own pack.
3. **Foundry pin:** → `312d70f`, set by SPEC-0013.
4. **Edges:** → `implements: [ADR-0007]`, `requires: [SPEC-0009, SPEC-0011, SPEC-0012]`.
