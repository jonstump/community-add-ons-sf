---
status: draft
date: 2026-12-17
implements: [ADR-0007]
requires: [SPEC-0009, SPEC-0011, SPEC-0012]
---

# SPEC-0014: Pathfinder Monster Core Content Pack

## Graph Edges

- **Implements:** [ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md) — the GM-side creature step: *Monster Core*'s bestiary becomes a read-only Compendium reference pack
- **Requires:** [SPEC-0009](../pf2e-player-core-2/spec.md) — reuses the `pf2e` books map, its combined build and its regression gate
- **Requires:** [SPEC-0011](../sf2e-gm-core/spec.md) — reuses the `item` reference type for the book's few items
- **Requires:** [SPEC-0012](../sf2e-alien-core/spec.md) — reuses the `creature` reference type and its builder
- **Follows:** [SPEC-0013](../pf2e-gm-core/spec.md) — the Pathfinder GM Core pack, which moved the `pf2e` packs to Foundry commit `312d70f`

## Overview

This spec adds `pf2e-monster-core`, a content pack for the upstream
`pathfinder-2e` sheet, holding *Pathfinder Monster Core*'s creatures and the
handful of items and spells the book prints under its own title. The data is
converted by the existing `scripts/foundry-pf2e/import_pf2e.py`. It is the
fourth book in the `pf2e` books map, after GM Core.

The pack declares its own `creature` and `item` content types in `_meta.json`,
identical to SPEC-0012's and SPEC-0011's. Grimoire shows them, read-only, in the
Pathfinder Compendium tab on 1.12.0 or later. Its one sheet type, `spell`, is
the sheet's own. The `pathfinder-2e` sheet is untouched. The Compendium records
a statblock and does the arithmetic; it does not roll or apply it (SPEC-0001
"Record and Arithmetic, Not Procedure").

Unlike Starfinder's *Alien Core*, the whole book goes to one pack, so no
`creature_packs` routing is needed. Foundry keeps the bestiary in a directory of
its own, `pathfinder-monster-core`.

At Foundry commit `312d70f`, the "Pathfinder Monster Core" title holds:

| Foundry directory | Foundry type | Documents (ORC) | Goes to |
|---|---|---|---|
| `pathfinder-monster-core` | npc | 492 | `creature` |
| `equipment` | weapon, equipment, consumable | 4 of 5 (one is OGL) | `item` |
| `spells` | spell | 3 | `spell` |
| `season-of-ghosts-bestiary`, `the-dead-gods-hand-bestiary` | npc | 5 | out of scope (adventure copies) |
| `bestiary-ability-glossary-srd`, `bestiary-family-ability-glossary` | action | 104 | out of scope (folded into each creature) |
| `bestiary-effects` | effect | 73 | out of scope (Foundry automation) |

Five creature names clash with earlier PF2E entries of another type — Fungus
Leshy, Gourd Leshy and Leaf Leshy (heritages), Nightmare and Shadow — and take
the `-creature` suffix.

Out of scope:

- the `pathfinder-2e` sheet itself, which stays unchanged;
- *Monster Core 2*, which is SPEC-0015;
- linking a creature to the spells or items it carries; cross-references stay text.

## Requirements

### Requirement: Pack Identity

The pack MUST be published as `content-packs/pf2e-monster-core/`. Its
`_meta.json` MUST set:

- `"pack_id": "pf2e-monster-core"`;
- `"schema_id": "pathfinder-2e"`;
- `"name": "Pathfinder Monster Core"`;
- an initial `"version": "1.0.0"`;
- `"license": "ORC"`;
- `"license_url": "https://paizo.com/orclicense"`;
- `"source_url": "https://github.com/foundryvtt/pf2e"`;
- `"source": "monster-core"`.

Its description MUST say that it holds ORC-licensed content from that one book
only, in the form `pf2e-player-core-2` uses.

#### Scenario: Pack published

- **WHEN** `python3 scripts/build_index.py` runs after the pack is added
- **THEN** `content-packs/index.json` lists `pf2e-monster-core` for the
  `pathfinder-2e` sheet, and the build reports no errors

### Requirement: Attribution From the Book

The pack's `attribution` MUST follow the structure of `pf2e-gm-core`'s, in this
order:

1. Paizo's ORC Notice;
2. the book's own Attribution line and then its copyright line and authors;
3. the Reserved Material disclaimer;
4. the Foundry Apache-2.0 provenance sentence.

The copyright line and authors MUST be copied word for word from the ORC notice
printed in the owner's copy of *Pathfinder Monster Core*. They MUST NOT come from
memory, from Foundry, or from a third-party listing. The pack README MUST record
the page the wording came from and the date it was copied.

#### Scenario: Attribution not from the book

- **WHEN** the authors list was taken from somewhere other than the book's ORC notice
- **THEN** the change does not meet this spec

### Requirement: Reference Types Reused

The pack MUST declare the `creature` content type with exactly the fields, types
and Foundry sources of SPEC-0012 "The creature content type", and the `item`
content type with exactly those of SPEC-0011 "The item content type". The
converter MUST build them with the same builders.

A creature's description MUST fold in its own items — Strikes, actions, spells
and the family abilities Foundry copies onto it — each under its name, as
SPEC-0012 does. A creature whose prose comes out empty MUST be described by its
level, size and traits.

`creature` and `item` MUST NOT be names the `pathfinder-2e` sheet declares.

#### Scenario: A statted creature

- **WHEN** the converter builds a Monster Core creature
- **THEN** its entry carries its numbers as fields, and its Strikes, actions and
  spells as plain paragraphs in its description

#### Scenario: Same fields in both systems

- **WHEN** a reviewer compares `pf2e-monster-core`'s and `sf2e-alien-core`'s
  `creature` declaration
- **THEN** they are identical

### Requirement: One Book, ORC Only

The pack MUST hold only items whose Foundry publication title is "Pathfinder
Monster Core" and whose licence is "ORC". Creatures MUST be read only from the
book's own directory, `pathfinder-monster-core`, so the copies Foundry keeps in
adventure bestiaries are not built.

It MUST hold the content files `creature.json`, `item.json` and `spell.json`.
A kind the book does not have gets no file.

An entry that refers to content from another book MUST keep that reference as
text only. The pack MUST NOT include the other book's entry.

#### Scenario: An adventure's copy of a creature

- **WHEN** Foundry records an `npc` in `season-of-ghosts-bestiary` with the title
  "Pathfinder Monster Core"
- **THEN** it is not read, and the pack holds only the book directory's creature

#### Scenario: An OGL item under the book's title

- **WHEN** an equipment document carries the title but the licence "OGL"
- **THEN** it is not in the pack

### Requirement: Converter Configuration

The converter's `pf2e` system configuration MUST gain the book `"Pathfinder
Monster Core": "pf2e-monster-core"`, **after** "Pathfinder GM Core" in its
`books` map, and a creature directory of `pathfinder-monster-core`.

Because Pathfinder keeps each bestiary in a directory of its own, the converter
MUST accept a list of creature directories (`creature_directories`), read in
order. The `sf2e` configuration's single directory MUST keep working, read as a
one-element list. This is the only logic change; id-claiming, filtering and
text-cleaning MUST NOT change.

#### Scenario: Book appended after GM Core

- **WHEN** all PF2E books are built in one run
- **THEN** the three earlier PF2E packs' ids are unchanged, and the five clashing
  creature names take the `-creature` suffix

#### Scenario: Starfinder unaffected by the list form

- **WHEN** all Starfinder books are built after the change
- **THEN** every Starfinder pack is byte-identical to before

### Requirement: Combined Build With Stable Ids

The PF2E packs MUST be generated in one converter run over every book in the
`books` map, sharing one id namespace. Regenerating `pf2e-player-core`,
`pf2e-player-core-2` and `pf2e-gm-core` in that run, at Foundry commit
`312d70f`, MUST produce their content files byte-identical to the ones committed
before this change. A pack built on its own with `--book` MUST NOT be committed.

#### Scenario: PF2E regression gate

- **WHEN** the converter regenerates all PF2E books at `312d70f`
- **THEN** the three earlier packs' content files are byte-identical to the committed ones

### Requirement: Rules Text Only Under Reserved Material

The pack MUST apply the `pf2e` Reserved Material denylist
(`scripts/foundry-pf2e/reserved/pf2e.txt`) as `pf2e-player-core-2` does.
Creatures and NPCs named after the setting are Reserved Material and are
dropped; a setting-named trait or language is left out of the field.

Before publication, a reviewer MUST read the generated pack for setting names the
denylist misses. A term added to the denylist MUST still leave the three earlier
PF2E packs byte-identical; a term that would change them MUST NOT be added in
this change.

The pack README MUST list every entry it drops, with the reason the converter
gives.

#### Scenario: Setting-named creature

- **WHEN** the converter meets a creature named after a reserved term
- **THEN** it is not written to the pack, and the README lists it as omitted

### Requirement: Pack README

The pack MUST have a `README.md` in the form of `pf2e-gm-core`'s, holding:

- a table of entries per content file;
- the sparse-checkout and converter commands that regenerate **all** PF2E packs
  together, the sparse-checkout list gaining `packs/pf2e/pathfinder-monster-core`,
  and Foundry commit `312d70f`;
- a note that the `creature` and `item` reference types need Grimoire **1.12.0
  or later** to show in the Compendium;
- the rules-text-only policy and the dropped entries;
- the licence section.

The earlier PF2E READMEs' sparse-checkout lists MUST gain the same directory.

#### Scenario: Regenerating from the README

- **WHEN** a maintainer follows the README's commands on `312d70f`
- **THEN** all PF2E packs are regenerated with no diff

### Requirement: Catalogue Registration

The change MUST:

- regenerate and commit `content-packs/index.json`;
- add the pack to the tables in `content-packs/README.md`,
  `character-sheets/README.md` (the `pathfinder-2e` row's content pack column)
  and the repository's `README.md`.

The `validate` and `grimoire-contract` CI jobs MUST pass.

#### Scenario: Contract job

- **WHEN** the PR adding the pack runs CI
- **THEN** `validate` and `grimoire-contract` both pass

### Requirement: Error Handling Standards

The converter MUST keep SPEC-0003 "Error Handling Standards" for the new book.
If the checkout has no ORC items for "Pathfinder Monster Core", or a listed
creature directory is missing, the converter MUST exit non-zero naming the book
or directory, and MUST write no pack files.

#### Scenario: Bestiary directory not checked out

- **WHEN** the sparse checkout lacks `packs/pf2e/pathfinder-monster-core`
- **THEN** the converter exits non-zero naming the directory, and leaves every committed pack untouched

## Security Requirements

The pack adds no HTTP surface. Every topic is governed by
[SPEC-0001](../character-sheet-format/spec.md) "Security Requirements", as
applied to packs in [SPEC-0003](../starfinder-2e/spec.md) "Security
Requirements". This capability does not change that baseline.

### Authentication

There are no endpoints. The pack is static files, published in
`content-packs/index.json` and checked by digest on install.

| Endpoint | Auth | Justification |
|----------|------|---------------|
| (none: static files in `content-packs/index.json`) | Public | The repository is the public add-on registry, and files are checked by digest on install |

### Rate Limiting

Not applicable: Grimoire owns it. No deviation.

### Security Headers

Not applicable: a pack has no layout or stylesheet. No deviation.

### Request Body Size Limits

Per SPEC-0002 "Content Entries": at most 20,000 entries and 32 MiB per content
file. The largest file, `creature.json` at under 500 entries with folded
statblock prose, MUST be measured in the PR; it is expected to be a few MiB,
well within the limit. No deviation.

### CSRF Protection

There are no forms or state-changing endpoints. No deviation.

### Redirect Validation

Only `https:` URLs are used in `_meta.json`. No deviation.
