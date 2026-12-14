# Design: Starfinder GM Core Content Pack

## Context

[ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md)
brings the GM-side books in as read-only Compendium reference packs. Each pack
declares its own content types in `_meta.json`, shaped like a sheet content type,
so a GM can look up a magic item or a hazard next to the campaign without the
`starfinder-2e` sheet changing.

[SPEC-0003](../starfinder-2e/spec.md) already generalised
`scripts/foundry-pf2e/import_pf2e.py`:

- it takes a system and a map of books to packs;
- it claims ids for every book in one shared namespace;
- it filters Reserved Material through a `Reserved` class built from each game's
  term files.

The three Starfinder packs proved the multi-book path. For Starfinder, the map
held Player Core, Tech Core and Galactic Ancestries. ADR-0007 now adds the
GM-side book and, with it, the `item` and `hazard` reference types.

A build on 2026-12-13, against a local Foundry sparse checkout (commit
`6b1bc5fd0`), showed:

- Foundry records **no** "Starfinder GM Core" publication title. The GM Core's
  gear, feats, ancestries, heritages and ancestry features sit under "Starfinder
  Absalom Station" — 107 equipment items, 82 feats, 2 ancestries, 10 heritages
  and 3 ancestry features — and the system's only ORC hazards (4) sit under
  "Starfinder Alien Core" in its bestiary;
- the three player books carry equipment of their own — Player Core 454, Tech
  Core 480, Galactic Ancestries 7 — which the `item` type now gives them;
- the denylist, seeded from the earlier books, did not yet know this book's
  place names (Daimalko), its beasts (kyokor) or its faction (the Stewards).

## Goals / Non-Goals

### Goals

- The GM Core's gear and hazards readable in the Starfinder Compendium, with the
  sheet unchanged.
- No change to any id or byte in the three earlier packs' existing files.
- A pack that upstream can review as plainly as `sf2e-galactic-ancestries`.

### Non-Goals

- Changes to the `starfinder-2e` sheet, its content types or its layouts.
- The creature step of ADR-0007, which gives each bestiary its own pack.
- The Pathfinder GM Core pack, sequenced separately.
- Linking entries across packs. Cross-references stay text, as in the core packs.

## Decisions

### The GM Core's items sit under two Foundry titles

**Choice**: `sf2e-gm-core` is built from "Starfinder Absalom Station" and
"Starfinder Alien Core", both appended after the three player books.

**Rationale**: Foundry has no "Starfinder GM Core" title. The GM Core is the
GM-facing core rulebook whose Pact Worlds chapter centres on Absalom Station,
and Foundry files that gear, those feats and those two ancestries under
"Starfinder Absalom Station". The system's only ORC hazards are statted in the
Alien Core bestiary, so they ride along under "Starfinder Alien Core". One run
claims ids for both titles in the one shared namespace.

**Alternatives considered**:

- Mapping the pack to a single title: this would orphan either the gear or the
  hazards, since no one title carries both.
- Folding the Society Scenarios and Adventure Paths into the pack: they are
  per-adventure, not the core book, and would bloat it with one-off content.

### A pack built from two titles merges per kind

**Choice**: when two books in the run map to the same `pack_id`, their rows are
combined per kind before writing, in book order.

**Rationale**: `run()` writes one file per kind per pack. Without merging, the
later title's file would overwrite the earlier title's. Absalom Station carries
the `item` kind and Alien Core also carries one `item` and all four `hazard`s,
so the merge keeps both. Ids are already claimed across the run, so a name clash
between the two titles takes the `-{kind}` suffix.

**Alternatives considered**:

- Letting the later book overwrite: this would silently drop Absalom Station's
  107 items.
- A separate pack per title: this would split one logical book across two packs,
  which the one-book-per-pack rule forbids.

### `item` and `hazard` are pack-owned types

**Choice**: the pack declares `item` and `hazard` in its `_meta.json` under
`content_types`; the sheet stays as it is.

**Rationale**: the `starfinder-2e` sheet declares ancestry, heritage, background,
class, feature, feat and spell. It declares no `item` and no `hazard`, so those
names are safe for the pack to own and the sheet wins no clash. Grimoire shows a
pack's own types, read-only, in the Compendium tab on 1.12.0 or later.

**Alternatives considered**:

- Adding the types to the sheet: this would reshape what `starfinder-2e`
  characters store, which ADR-0007 declines.

### A hazard's publication and mechanics live under `system.details`

**Choice**: the hazard builder reads publication from `system.details.publication`
and its disable, reset and routine from `system.details`.

**Rationale**: unlike every other Foundry document, a hazard keeps its
publication off `system.publication`. Reading the wrong field would match no
hazard to a book. The loader falls back to `system.publication` when
`system.details` carries no title, so a future Foundry that moves the field does
not break the build.

**Alternatives considered**:

- Assuming `system.publication`: this would find no hazards, since they keep the
  field elsewhere.

### The denylist additions must not touch the earlier packs

**Choice**: setting terms found while reviewing the GM Core may be added to
`reserved/sf2e.txt` only if the three earlier packs stay byte-identical.

**Rationale**: it keeps this PR to one concern and keeps the regression gate
meaningful. The terms the review added — Daimalko, kyokor, Stewards — appear in
the new pack's text; the earlier packs regenerate byte-identical.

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
    C->>F: read packs/sf2e/* (ORC, Alien Core)
    C->>C: claim ids (suffix on clash)
    C->>P1: rewrite content files + item.json (existing must be byte-identical)
    C->>P2: rewrite content files + item.json (existing must be byte-identical)
    C->>P3: rewrite content files + item.json (existing must be byte-identical)
    C->>P4: merge Absalom Station + Alien Core, write six content files
    M->>B: build indexes
    B->>B: ids unique within each content file
    B-->>M: index.json + digests
```

## Risks / Trade-offs

- **A Foundry update changes the GM Core's text or adds items, and some new name
  clashes with a player book.** → The new item takes a suffix, and the player
  books are unaffected. Ids already published stay put unless Foundry renames
  the item.
- **The two source titles overlap.** → Absalom Station and Alien Core are merged
  per kind, and the shared id namespace suffixes a clash, so neither title's
  entries are lost.
- **Setting names that the denylist misses** (the new book's planet, beasts,
  faction). → A manual review before publication, with additions gated on the
  three earlier packs staying byte-identical.
- **The denylist grows with each book and needs a careful read.** → The README
  lists every drop so a reviewer can check them.
- **The attribution depends on the owner's copy.** → The README records the source
  and date. A reviewer can check it against any copy of the book.

## Migration Plan

`sf2e-gm-core` is new, so there is nothing to migrate for it. The three earlier
packs are regenerated but their existing files must be byte-identical; they gain
an `item.json` and a `content_types` entry. If an existing file is not
byte-identical, the change stops there. The rollback is to remove the pack
directory and the two `books` entries, and rebuild the indexes.

## Open Questions

- Should the `item` type's `price` stay text (so "3 gp, 2 sp" reads as printed)
  or become a number? Text keeps the book's denomination order; a number would
  lose it. This spec keeps text.
- Should a future creature step reuse this pack's `hazard` field names, or define
  its own? The sheet wins a clash, so a creature pack would need names the sheet
  does not declare.

## Clarification Log

1. **Which Foundry title is the GM Core?** → Foundry has no "Starfinder GM Core"
   title; the gear and feats sit under "Starfinder Absalom Station" and the
   hazards under "Starfinder Alien Core". Both build the one pack.
2. **Graph edges:** → `implements: [ADR-0007]`, `requires: [SPEC-0003]`.
3. **Numbering:** SPEC-0010 is taken by the Starfinder Galactic Ancestries pack,
   so this is SPEC-0011.
4. **Two titles, one pack:** → rows are merged per kind before writing, in book
   order, so the later title's entries append rather than overwrite.