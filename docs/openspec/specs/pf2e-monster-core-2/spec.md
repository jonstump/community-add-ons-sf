---
status: draft
date: 2026-12-17
implements: [ADR-0007]
requires: [SPEC-0009, SPEC-0011, SPEC-0012]
---

# SPEC-0015: Pathfinder Monster Core 2 Content Pack

## Graph Edges

- **Implements:** [ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md) — the GM-side creature step: *Monster Core 2*'s bestiary becomes a read-only Compendium reference pack
- **Requires:** [SPEC-0009](../pf2e-player-core-2/spec.md) — reuses the `pf2e` books map, its combined build and its regression gate
- **Requires:** [SPEC-0011](../sf2e-gm-core/spec.md) — reuses the `item` and `hazard` reference types for the book's few items and its one hazard
- **Requires:** [SPEC-0012](../sf2e-alien-core/spec.md) — reuses the `creature` reference type and its builder
- **Follows:** [SPEC-0014](../pf2e-monster-core/spec.md) — the Monster Core pack, which made the creature directory a list

## Overview

This spec adds `pf2e-monster-core-2`, a content pack for the upstream
`pathfinder-2e` sheet, holding *Pathfinder Monster Core 2*'s creatures and the
few items, spells and the one hazard the book prints under its own title. It is
the fifth book in the `pf2e` books map, after *Monster Core*, and follows
SPEC-0014 in every respect but the book.

At Foundry commit `312d70f`, the "Pathfinder Monster Core 2" title holds, all
under ORC:

| Foundry directory | Foundry type | Documents | Goes to |
|---|---|---|---|
| `pathfinder-monster-core-2` | npc | 445 | `creature` |
| `pathfinder-monster-core-2` | hazard | 1 (Sportlebore) | `hazard` |
| `equipment` | weapon, equipment | 2 | `item` |
| `spells` | spell | 2 | `spell` |
| `season-of-ghosts-bestiary` | npc | 1 | out of scope (adventure copy) |
| `bestiary-family-ability-glossary` | action | 34 | out of scope (folded into each creature) |
| `bestiary-effects` | effect | 40 | out of scope (Foundry automation) |

No name in the book clashes with an earlier PF2E entry, so no id takes a suffix.

Out of scope:

- the `pathfinder-2e` sheet itself, which stays unchanged;
- *NPC Core*, which ADR-0007 lists but which is not yet specified;
- linking a creature to the spells or items it carries.

## Requirements

### Requirement: Pack Identity

The pack MUST be published as `content-packs/pf2e-monster-core-2/`. Its
`_meta.json` MUST set:

- `"pack_id": "pf2e-monster-core-2"`;
- `"schema_id": "pathfinder-2e"`;
- `"name": "Pathfinder Monster Core 2"`;
- an initial `"version": "1.0.0"`;
- `"license": "ORC"`;
- `"license_url": "https://paizo.com/orclicense"`;
- `"source_url": "https://github.com/foundryvtt/pf2e"`;
- `"source": "monster-core-2"`.

Its description MUST say that it holds ORC-licensed content from that one book
only, in the form `pf2e-player-core-2` uses.

#### Scenario: Pack published

- **WHEN** `python3 scripts/build_index.py` runs after the pack is added
- **THEN** `content-packs/index.json` lists `pf2e-monster-core-2` for the
  `pathfinder-2e` sheet, and the build reports no errors

### Requirement: Attribution From the Book

The pack's `attribution` MUST follow the structure of `pf2e-monster-core`'s, in
this order:

1. Paizo's ORC Notice;
2. the book's own Attribution line and then its copyright line and authors;
3. the Reserved Material disclaimer;
4. the Foundry Apache-2.0 provenance sentence.

The copyright line and authors MUST be copied word for word from the ORC notice
printed in the owner's copy of *Pathfinder Monster Core 2*. They MUST NOT come
from memory, from Foundry, or from a third-party listing. The pack README MUST
record the page the wording came from and the date it was copied.

#### Scenario: Attribution not from the book

- **WHEN** the authors list was taken from somewhere other than the book's ORC notice
- **THEN** the change does not meet this spec

### Requirement: Reference Types Reused

The pack MUST declare the `creature` content type exactly as SPEC-0012 "The
creature content type" does, and the `item` and `hazard` content types exactly
as SPEC-0011 does. The converter MUST build them with the same builders, and
creature descriptions MUST fold in each creature's own items as SPEC-0014
"Reference Types Reused" requires.

`creature`, `item` and `hazard` MUST NOT be names the `pathfinder-2e` sheet
declares.

#### Scenario: The book's hazard

- **WHEN** the converter builds Sportlebore
- **THEN** it is an entry of `hazard.json` in this pack, with every field the
  `hazard` type declares, and not a creature

### Requirement: One Book, ORC Only

The pack MUST hold only items whose Foundry publication title is "Pathfinder
Monster Core 2" and whose licence is "ORC". Creatures and the book's hazard MUST
be read only from the book's own directory, `pathfinder-monster-core-2`, and
from `hazards`; adventure copies MUST NOT be built.

It MUST hold the content files `creature.json`, `hazard.json`, `item.json` and
`spell.json`. A kind the book does not have gets no file.

An entry that refers to content from another book MUST keep that reference as
text only.

#### Scenario: An adventure's copy of a creature

- **WHEN** Foundry records an `npc` in `season-of-ghosts-bestiary` with the title
  "Pathfinder Monster Core 2"
- **THEN** it is not read

### Requirement: Converter Configuration

The converter's `pf2e` system configuration MUST:

- gain the book `"Pathfinder Monster Core 2": "pf2e-monster-core-2"`, **after**
  "Pathfinder Monster Core" in its `books` map;
- append `pathfinder-monster-core-2` to its `creature_directories`;
- make its hazard directory a list, `["hazards", "pathfinder-monster-core-2"]`,
  read the way SPEC-0014 reads the creature directories, with a single string
  still accepted as a one-element list.

The id-claiming, filtering and text-cleaning logic MUST NOT change.

#### Scenario: Book appended after Monster Core

- **WHEN** all PF2E books are built in one run
- **THEN** the four earlier PF2E packs' ids are unchanged

#### Scenario: GM Core hazards unaffected by the list

- **WHEN** the hazard directory becomes a list
- **THEN** `pf2e-gm-core/hazard.json` and every Starfinder pack are byte-identical to before

### Requirement: Combined Build With Stable Ids

The PF2E packs MUST be generated in one converter run over every book in the
`books` map, sharing one id namespace. Regenerating `pf2e-player-core`,
`pf2e-player-core-2`, `pf2e-gm-core` and `pf2e-monster-core` in that run, at
Foundry commit `312d70f`, MUST produce their content files byte-identical to the
ones committed before this change. A pack built on its own with `--book` MUST
NOT be committed.

#### Scenario: PF2E regression gate

- **WHEN** the converter regenerates all PF2E books at `312d70f`
- **THEN** the four earlier packs' content files are byte-identical to the committed ones

### Requirement: Rules Text Only Under Reserved Material

The pack MUST apply the `pf2e` Reserved Material denylist as SPEC-0014 does.
Creatures and NPCs named after the setting are dropped; a setting-named trait or
language is left out of the field.

Before publication, a reviewer MUST read the generated pack for setting names the
denylist misses. A term added to the denylist MUST still leave the four earlier
PF2E packs byte-identical.

The pack README MUST list every entry it drops, with the reason the converter
gives.

#### Scenario: Setting-named creature

- **WHEN** the converter meets a creature named after a reserved term
- **THEN** it is not written to the pack, and the README lists it as omitted

### Requirement: Pack README

The pack MUST have a `README.md` in the form of `pf2e-monster-core`'s, holding:

- a table of entries per content file;
- the sparse-checkout and converter commands that regenerate **all** PF2E packs
  together, the sparse-checkout list gaining
  `packs/pf2e/pathfinder-monster-core-2`, and Foundry commit `312d70f`;
- a note that the `creature`, `hazard` and `item` reference types need Grimoire
  **1.12.0 or later** to show in the Compendium;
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
If the checkout has no ORC items for "Pathfinder Monster Core 2", or a listed
creature or hazard directory is missing, the converter MUST exit non-zero naming
the book or directory, and MUST write no pack files.

#### Scenario: Bestiary directory not checked out

- **WHEN** the sparse checkout lacks `packs/pf2e/pathfinder-monster-core-2`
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
file. The largest file, `creature.json` at under 450 entries, MUST be measured in
the PR; it is expected to be well within the limit. No deviation.

### CSRF Protection

There are no forms or state-changing endpoints. No deviation.

### Redirect Validation

Only `https:` URLs are used in `_meta.json`. No deviation.
