# Design: Starfinder Galactic Ancestries Content Pack

## Context

[ADR-0006](../../../adrs/ADR-0006-starfinder-2e-content-packs-per-orc-rulebook.md)
adds one content pack per player-facing ORC rulebook for the `starfinder-2e`
sheet, starting with *Starfinder Galactic Ancestries*. The owner wants the
ancestries, heritages and feats a Starfinder table picks from.

[SPEC-0003](../starfinder-2e/spec.md) already generalised
`scripts/foundry-pf2e/import_pf2e.py`:

- it takes a system and a map of books to packs;
- it claims ids for every book in one shared namespace;
- it filters Reserved Material through a `Reserved` class built from each game's
  term files.

The two Starfinder packs proved the multi-book path. For Starfinder, the map has
so far held Player Core and Tech Core.

A dry run on 2026-12-13, with the converter synced from upstream, against a local
Foundry sparse checkout (commit `6b1bc5fd0`) built Galactic Ancestries with no
code change beyond the books map:

- 28 ancestries, 187 heritages, 28 ancestry features and 783 feats before the
  Reserved Material review;
- the book has no classes, backgrounds or spells, so three of the converter's
  usual files came out empty;
- only one id took a type suffix against the earlier packs, `prehensile-tail-feature`;
- the denylist, seeded from the two core books, did not yet know the new book's
  place names (Apostae, Izalraan), its peoples and factions, or its deities.

It also showed the one behaviour change ADR-0006 allows: a type the book does not
have should get no file, rather than an empty one.

## Goals / Non-Goals

### Goals

- Galactic Ancestries content pickable on the `starfinder-2e` sheet, unchanged.
- No change to any id or byte in `sf2e-player-core` or `sf2e-tech-core`.
- A pack that upstream can review as plainly as `sf2e-player-core`.

### Non-Goals

- Changes to the `starfinder-2e` sheet, its content types or its layouts.
- Any other book. Each one is its own pack under ADR-0006.
- The GM-side books, which ADR-0007 decides.
- Linking entries across packs. Prerequisites stay text, as in the core packs.
- Equipment.

## Decisions

### Append the book; never insert it

**Choice**: "Starfinder Galactic Ancestries" goes after "Starfinder Tech Core" in
the `books` map, and all three books build in one run.

**Rationale**: `claim()` gives the plain slug to whichever book reaches a name
first. If the two core books come first, their ids never change, and the clashes
from Galactic Ancestries take a type suffix. The order of the map is therefore
part of the id contract.

**Alternatives considered**:

- Inserting the book before the core books: this would shift the core books' ids,
  breaking the regression gate.
- A separate id namespace per book: this allows the same id in two packs for one
  sheet, which a character's reference would make ambiguous.

### A type the book does not have gets no file

**Choice**: when a book has no entries of one type, the converter writes no file
for it, rather than an empty one. Galactic Ancestries has no classes, backgrounds
or spells, so its pack holds `ancestry.json`, `heritage.json`, `feature.json` and
`feat.json`, and nothing else.

**Rationale**: an empty `class.json` is noise a reader has to open to discover it
holds nothing. The change leaves the existing packs unchanged, because they have
every type. This is the converter's one behaviour change for the book.

**Alternatives considered**:

- Writing empty files anyway: this keeps seven files per pack regardless of the
  book, and an empty file reads as a bug.
- Omitting the type from the sheet's content types: this would change the sheet,
  which is out of scope.

### The traits field is filtered like the other list fields

**Choice**: a trait that names the setting is left out of an entry's `traits`
field, the way languages, lores and prerequisites already are. The Gap-Touched
heritage's trait, for example, does not survive in the feats that carry it.

**Rationale**: `traits` is the one list field that was not run through the
denylist, so a setting-named trait rode along in feats whose descriptions had
already been scrubbed. Filtering it makes the field consistent, and leaves the
existing packs byte-identical because none of their traits name a term.

**Alternatives considered**:

- Leaving `traits` unfiltered and exempting the new pack from the reserved-term
  test: this ships a field the test exists to police, for one book.

### Attribution copied from the owner's book

**Choice**: Galactic Ancestries' copyright line and authors are copied from the
ORC notice in the owner's copy of the book.

**Rationale**: The ORC License requires the Licensed Material's attribution as
printed. Foundry does not store attribution. The book is the primary source, as it
was for `sf2e-player-core` and `pf2e-player-core-2`.

### Denylist additions must not touch the core packs

**Choice**: Setting terms found while reviewing Galactic Ancestries may be added
to `reserved/sf2e.txt` only if `sf2e-player-core` and `sf2e-tech-core` stay
byte-identical. Otherwise the addition is its own change to that pack.

**Rationale**: It keeps this PR to one concern, which upstream asked for, and
keeps the regression gate meaningful. The terms the review added are all absent
from the two core books, so the gate holds.

## Architecture

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant C as import_pf2e.py --system sf2e
    participant F as Foundry checkout (6b1bc5fd0)
    participant P1 as sf2e-player-core
    participant P2 as sf2e-tech-core
    participant P3 as sf2e-galactic-ancestries
    participant B as build_index.py
    M->>C: run (no --book)
    C->>F: read packs/sf2e/* (ORC, Player Core)
    C->>C: claim ids (plain slugs)
    C->>F: read packs/sf2e/* (ORC, Tech Core)
    C->>C: claim ids (suffix on clash)
    C->>F: read packs/sf2e/* (ORC, Galactic Ancestries)
    C->>C: claim ids (suffix on clash)
    C->>P1: rewrite content files (must be byte-identical)
    C->>P2: rewrite content files (must be byte-identical)
    C->>P3: write four content files
    M->>B: build indexes
    B->>B: ids unique within each content file
    B-->>M: index.json + digests
```

## Risks / Trade-offs

- **A Foundry update changes Galactic Ancestries' text or adds items, and some new
  name clashes with a core book.** → The new item takes a suffix, and the core
  books are unaffected. Ids already published stay put unless Foundry renames the
  item.
- **A later book is inserted before Galactic Ancestries in the map.** → ADR-0006
  and the README require appending. The byte-identical gate and the review of the
  regenerated diff would show shifted ids.
- **Setting names that the denylist misses** (the new book's deities, ancestry
  homelands). → A manual review before publication, with additions gated on the
  two core packs staying byte-identical.
- **The denylist grows with each book and needs a careful read.** → Galactic
  Ancestries has over a thousand entries to read, more than either core book. The
  README lists every drop so a reviewer can check them.
- **The attribution depends on the owner's copy.** → The README records the source
  and date. A reviewer can check it against any copy of the book.

## Migration Plan

New pack, so there is nothing to migrate. `sf2e-player-core` and
`sf2e-tech-core` are regenerated but must be byte-identical. If they are not, the
change stops there. The rollback is to remove the pack directory and the `books`
entry, and rebuild the indexes.

## Open Questions

- Do any Galactic Ancestries features or feats need a property the
  `starfinder-2e` sheet does not declare? The dry run produced only declared
  properties. The owner's character build will confirm it.
- Should the Versatile heritages, which belong to no ancestry, be checked against
  the sheet's mismatch warning, as for the core packs' Versatile heritages?
- Should the traits filter also apply to a future book whose ancestries carry
  setting-named traits, or is the current per-field filtering enough until one
  appears?

## Clarification Log

1. **Attribution source:** Foundry has no credits. → *Copied from the owner's copy
   of the book.*
2. **Graph edges:** → *`implements: [ADR-0006]`, `requires: [SPEC-0003]`.*
3. **Numbering:** SPEC-0009 is taken by the Pathfinder Player Core 2 pack, so this
   is SPEC-0010.
4. **Missing types:** → *A type the book does not have gets no file, rather than an
   empty one, per ADR-0006.*