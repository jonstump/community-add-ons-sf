# Design: Pathfinder GM Core Content Pack

## Context

[ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md)
brings GM-side books in as read-only Compendium reference packs, in three steps:
equipment (into the player packs and new GM Core packs), hazards, then
creatures. Starfinder did all three in
[SPEC-0011](../sf2e-gm-core/spec.md) and
[SPEC-0012](../sf2e-alien-core/spec.md). This spec does steps 1 and 2 for
Pathfinder. ADR-0007's gate — `pf2e-player-core-2` and
`sf2e-galactic-ancestries` merged — is met.

The converter already does most of the work:

- SPEC-0011 added the `item` and `hazard` builders, and the loader reads
  `equipment` for every system;
- the `pf2e` configuration already names `hazard_directory: "hazards"`;
- so a combined `pf2e` run today already writes an `item.json` into both player
  packs. Those files were never committed.

A survey of Foundry at `312d70f` (2026-12-14) found 934 ORC
documents under "Pathfinder GM Core": 757 equipment, 32 hazards, 1 spell,
23 vehicles, 42 actions and 79 effects. Only two GM Core names clash with
earlier PF2E books (Invisibility and Ready), and neither is of a kind this pack
writes.

## Goals / Non-Goals

### Goals

- GM Core's magic items, treasure and hazards readable in the Pathfinder Compendium.
- Player Core 2 gear readable there too, and Player Core's ids claimed for when
  its gear can ship, closing most of ADR-0007's largest gap.
- The same `item` and `hazard` types in both systems.
- No id lost from the two published player packs.

### Non-Goals

- Changes to the `pathfinder-2e` sheet, or picking gear from a catalog.
- Vehicles and subsystem actions (chases, influence, research): they need types
  of their own and a spec of their own.
- Monster Core, Monster Core 2 and NPC Core creatures.
- Moving the Starfinder packs to the new Foundry commit.

## Decisions

### Player-pack equipment lands in the GM Core change, except Player Core's

**Choice**: `pf2e-player-core-2` gains `item.json` in this change, as SPEC-0011
did for Starfinder. `pf2e-player-core`'s gear is built and its ids claimed, but
its file is withheld.

**Rationale**: the converter already produces these files from a combined run.
But Grimoire's own contract test, run by this repository's `grimoire-contract`
job, asserts that `pf2e-player-core` holds exactly the `pathfinder-2e` sheet's
seven types and their entry count; an `item.json` there fails it (found in #116).
No such test covers `pf2e-player-core-2` or the Starfinder packs. Claiming the
ids anyway means the gear can ship later, once Grimoire's test allows a pack's
own reference types, without moving any id. `pf2e-player-core-2` rises to 1.1.0;
`pf2e-player-core` to 1.0.2 for its text changes.

**Alternatives considered**:

- Withholding both player packs' gear: consistent, but leaves out Player Core 2's
  gear for a test that does not cover it.
- Keeping Player Core's gear and changing Grimoire's test upstream: the contract
  job would stay red, and no PR could merge, until Grimoire merged the change.
- Skipping Player Core's items in the build: later books' suffixes would change
  when the gear ships.

### Move the `pf2e` Foundry pin to `312d70f`

**Choice**: the `pf2e` packs are regenerated from `312d70f`; `sf2e` packs stay on
`6b1bc5fd0`.

**Rationale**: `312d70f` (2026-12-14) is a public commit of foundryvtt/pf2e, so
anyone can rebuild from it, and it carries Foundry's errata since 2026-12-02. The
move was first pinned to `b750770`, a commit of the owner's private fork that is
`312d70f` plus starship work; nothing the packs read differs between the two. A dry run showed every existing id survives and five
entries' text changes. The byte-identical gate of SPEC-0009 is replaced, for
this one change, by an id-survival gate plus a reviewed list of text changes.
After the move, byte-identical regeneration at `312d70f` is the gate again.

**Alternatives considered**:

- Stay on `6b1bc5fd0`: keeps the byte-identical gate, but the new packs would
  start a fortnight behind Foundry and a bump would still come later.
- Move Starfinder too: it would widen this PR into packs it is not about.

### Reuse the Starfinder types verbatim

**Choice**: `item` and `hazard` are declared with exactly SPEC-0011's fields.

**Rationale**: one builder per type, one set of field names to learn, and the
Compendium reads the same in both systems. The `pathfinder-2e` sheet declares
none of those names, so the sheet wins no clash. This answers SPEC-0012's open
question for the item and hazard types.

### Treasure is an item

**Choice**: Foundry's `treasure` documents become `item` entries with category
`Treasure`.

**Rationale**: GM Core's treasure tables list art objects and gems by level and
price, which is what the `item` type holds. A separate type would duplicate it.

## Architecture

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant C as import_pf2e.py --system pf2e
    participant F as Foundry checkout (312d70f)
    participant P1 as pf2e-player-core
    participant P2 as pf2e-player-core-2
    participant P3 as pf2e-gm-core
    participant B as build_index.py
    M->>C: run (no --book)
    C->>F: read packs/pf2e/* (ORC, Player Core)
    C->>C: claim ids (plain slugs)
    C->>F: read packs/pf2e/* (ORC, Player Core 2)
    C->>C: claim ids (suffix on clash)
    C->>F: read equipment, hazards, spells (ORC, GM Core)
    C->>C: claim ids (suffix on clash)
    C->>P1: rewrite 7 files (ids survive); item.json withheld
    C->>P2: rewrite 7 files (ids survive) + new item.json
    C->>P3: write item.json, hazard.json, spell.json
    M->>M: review text diffs in P1, P2; bump P1 to 1.0.2, P2 to 1.1.0
    M->>B: build indexes
    B-->>M: index.json + digests
```

## Risks / Trade-offs

- **Foundry errata loses rules text** (Web's defense went empty in the dry run;
  Foundry dropped its single save on purpose). → Every changed entry is listed
  and reviewed before merge; a loss is fixed in the converter or confirmed
  against Foundry.
- **Language-file text applies to Pathfinder only.** Resolving `@Localize` from
  `static/lang` is switched on for `pf2e` alone, so the Starfinder packs stay
  byte-identical; Starfinder's keys still read as their words until a
  Starfinder change turns it on.
- **The upstream PR touches upstream's `pf2e-player-core`.** → The change only
  adds a file, raises the version and carries listed errata; no id moves. The PR
  description says so.
- **GM Core holds named artifacts and deity-linked items.** → The denylist plus
  a manual review; every drop listed in the README.
- **Treasure and consumables make `item.json` the largest file so far.** → Under
  760 entries, well within SPEC-0002's limits.

## Migration Plan

`pf2e-gm-core` is new. `pf2e-player-core-2` gains `item.json` and a minor version,
and `pf2e-player-core` a patch version for its text changes;
Grimoire offers the update, and existing characters' stored ids are untouched.
Rollback: remove the pack, the `item.json` files and `item` declarations, revert
the versions and the books-map entry, regenerate at the previous pin, and
rebuild the indexes.

## Open Questions

- When should Player Core's gear ship? It needs Grimoire's `test_pathfinder_pack.py`
  to allow a pack's own reference types next to the sheet's seven.
- Vehicles: a `vehicle` type for GM Core's 23 vehicles, or never? A later spec decides.
- NPC Core: ADR-0007 names it; it is not yet specified.

## Clarification Log

1. **Artifact:** ADR-0007 already decides these packs, so the request for ADRs
   became specs, as for Starfinder.
2. **Player-pack equipment:** → added in this change.
3. **Foundry pin:** → move `pf2e` to `312d70f`.
4. **Edges:** → `implements: [ADR-0007]`, `requires: [SPEC-0009, SPEC-0011]`.
