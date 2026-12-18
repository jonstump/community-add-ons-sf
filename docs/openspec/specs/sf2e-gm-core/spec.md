---
status: draft
date: 2026-12-13
implements: [ADR-0007]
requires: [SPEC-0003]
---

# SPEC-0011: Starfinder GM Core Content Pack

## Graph Edges

- **Implements:** [ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md) — the GM-side Starfinder book becomes a read-only Compendium reference pack, declaring its own `item` and `hazard` content types
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md) — reuses its shared Foundry converter, its one-id-namespace-per-run rule, and its Reserved Material denylist

## Overview

This spec adds `sf2e-gm-core`, a content pack for the `starfinder-2e` sheet, and
with it the two reference content types ADR-0007 introduces. The pack holds the
*Starfinder GM Core* rulebook's gear, feats, ancestries, heritages, ancestry
features and hazards, converted from Foundry VTT's pf2e system by the existing
`scripts/foundry-pf2e/import_pf2e.py`. It is the first GM-side pack under
ADR-0007 and the fourth book in the `sf2e` books map, after Player Core, Tech
Core and Galactic Ancestries.

Unlike the player packs, whose types the `starfinder-2e` sheet declares, this
pack declares two content types of its own in `_meta.json`: `item` for
equipment and `hazard`. Grimoire shows them, read-only, in the Starfinder
Compendium tab on 1.12.0 or later. The sheet is untouched.

Foundry records no "Starfinder GM Core" publication title. The GM Core's
equipment, feats, ancestries, heritages and ancestry features sit under
"Starfinder Absalom Station" — the Pact Worlds location the book's chapter
centres on — and the system's only ORC hazards sit under "Starfinder Alien
Core" in its bestiary. So the pack is built from both titles in one run, and
the three player packs gain an `item.json` of their own gear in the same run.

A build on 2026-12-13 against Foundry commit `6b1bc5fd0` produced:

| Type | Entries | Notes |
|---|---|---|
| Ancestry | 2 | Gnarefuroid and Nuar |
| Heritage | 10 | Heritages of those two ancestries |
| Feature | 3 | Ancestry features |
| Feat | 82 | General, skill and ancestry feats |
| Item | 96 | Weapons, armor, gear, consumables and magic items |
| Hazard | 4 | The system's ORC hazards |

The book has no classes, backgrounds or spells, so the pack holds six content
files. A Reserved Material review of the generated text added the setting terms
the earlier books did not use — the planet Daimalko, its kyokor, and the
Stewards — to `reserved/sf2e.txt`. That review left twelve entries out, listed
in the pack README.

Out of scope:

- the `starfinder-2e` sheet itself, which stays unchanged;
- the GM-side creature step of ADR-0007, which is its own spec;
- the Pathfinder GM Core pack, which ADR-0007 sequences separately.

## Requirements

### Requirement: Pack Identity

The pack MUST be published as `content-packs/sf2e-gm-core/`. Its `_meta.json`
MUST set:

- `"pack_id": "sf2e-gm-core"`;
- `"schema_id": "starfinder-2e"`;
- `"name": "Starfinder GM Core"`;
- an initial `"version": "1.0.0"`;
- `"license": "ORC"`;
- `"license_url": "https://paizo.com/orclicense"`;
- `"source_url": "https://github.com/foundryvtt/pf2e"`;
- `"source": "sf-gm-core"`.

Its description MUST say that it holds ORC-licensed content from that one book
only, in the form `sf2e-player-core` uses.

#### Scenario: Pack published

- **WHEN** `python3 scripts/build_index.py` runs after the pack is added
- **THEN** `content-packs/index.json` lists `sf2e-gm-core` for the
  `starfinder-2e` sheet, and the build reports no errors

### Requirement: Attribution From the Book

The pack's `attribution` MUST follow the structure of `sf2e-galactic-ancestries`'s,
in this order:

1. Paizo's ORC Notice;
2. the book's own Attribution line and then its copyright line and authors;
3. the Reserved Material disclaimer;
4. the Foundry Apache-2.0 provenance sentence.

The copyright line and authors MUST be copied word for word from the ORC notice
printed on page 262 of the owner's copy of *Starfinder GM Core*: "Starfinder GM
Core © 2025 Paizo Inc., Authors: Jessica Catalan, Thurston Hillman, Jenny
Jarzabski, Mike Kimmel, and Dustin Knight." They MUST NOT come from memory, from
Foundry, or from a third-party listing. The pack README MUST record that the
wording came from the book's ORC notice, and the date it was copied.

#### Scenario: Attribution not from the book

- **WHEN** the authors list was taken from somewhere other than the book's ORC notice
- **THEN** the change does not meet this spec

### Requirement: The item content type

The pack declares an `item` content type in `_meta.json`, shaped like a sheet
content type. It holds at least the fields ADR-0007 names — name, level, price,
Bulk, traits, usage and description — and MUST declare every property an entry
carries. The converter writes:

| Field | Type | From Foundry |
|---|---|---|
| `name` | text | the item's name |
| `level` | number | `system.level.value` |
| `price` | text | `system.price.value` denoms, highest first; when `system.price.per` is above 1, ` per N` follows (`1 sp per 10`) |
| `bulk` | text | `system.bulk.value`; 0.1 reads `L` |
| `traits` | text | `system.traits.value`, setting-named traits left out |
| `rarity` | text | `system.traits.rarity` |
| `usage` | text | `system.usage.value` as words, abbreviated ids spelled out |
| `category` | text | the Foundry item type: Weapon, Armor, Consumable, and so on |
| `description` | textarea | `system.description.value`, rules text only |

`item` and `hazard` MUST NOT be names the `starfinder-2e` sheet declares, so the
sheet wins no clash; the sheet declares ancestry, heritage, background, class,
feature, feat and spell.

#### Scenario: A weapon entry

- **WHEN** the converter builds a weapon
- **THEN** its entry carries name, level, price, bulk, traits, rarity, usage,
  category and description, and nothing the type does not declare

#### Scenario: A price set for a bundle

- **WHEN** the converter builds an item whose Foundry price is `{"per": 10, "value": {"sp": 1}}`
- **THEN** its `price` reads `1 sp per 10`, as the book prints Arrows (10) for 1 sp
- **AND** an item whose `per` is 1 or absent reads its price alone

### Requirement: The hazard content type

The pack declares a `hazard` content type in `_meta.json`. A hazard's
publication sits at `system.details.publication`, not `system.publication`, and
its disable, reset and routine sit under `system.details`. The converter writes:

| Field | Type | From Foundry |
|---|---|---|
| `name` | text | the hazard's name |
| `level` | number | `system.details.level.value` |
| `traits` | text | `system.traits.value`, setting-named traits left out |
| `rarity` | text | `system.traits.rarity` |
| `ac` | text | `system.attributes.ac.value`, empty when the hazard has none |
| `hp` | number | `system.attributes.hp.value`, left out when the hazard has none |
| `hardness` | number | `system.attributes.hardness`, left out when the hazard has none |
| `hp_details` | text | `system.attributes.hp.details`, rules text only |
| `saves` | text | Fortitude, Reflex and Will, each left out when it is null |
| `complexity` | text | `Complex` when `system.details.isComplex`, else `Simple` |
| `disable` | text | `system.details.disable`, rules text only |
| `reset` | text | `system.details.reset`, rules text only |
| `routine` | text | `system.details.routine`, plus the hazard's own reactions |
| `description` | textarea | `system.details.description`, rules text only |

A hazard has Hit Points when `system.attributes.hp.max` is above 0. This is how
Foundry works out `hasHealth` when the actor loads; the stored flag is often
stale. Foundry fills a hazard with placeholders until stats are entered: AC 10,
0 Hit Points, hardness 0 and saves of 0. The converter MUST NOT write those as
stats. When the hazard has no Hit Points:

- `ac` MUST be empty, unless the AC is set and is not 10;
- `hp` and `hardness` MUST be left out of the entry;
- `hp_details` and `saves` MUST be empty.

When it has Hit Points, a null save MUST be left out of `saves`, never written as
"None", and a null hardness MUST be left out, never written as `null`. A number
field the hazard has no value for is left out rather than written as 0, so the
Compendium shows it blank. `hp_details` that names the setting is emptied, and
its hazard is kept.

#### Scenario: A haunt with no defences

- **WHEN** the converter builds a hazard whose `hp.max` is 0, with Foundry's AC 10 and saves of 0
- **THEN** its entry has an empty `ac`, `saves` and `hp_details`, and no `hp` or `hardness`

#### Scenario: A trap with a null save

- **WHEN** the converter builds a hazard with Hit Points whose Will save is null
- **THEN** its `saves` reads "Fortitude 12, Reflex 8" and does not mention Will

#### Scenario: A trap with an HP note

- **WHEN** the converter builds a hazard whose `hp.details` is "Joint Hardness: 16, Joint HP: 64 (BT 32)"
- **THEN** its `hp_details` carries that text

#### Scenario: A complex hazard

- **WHEN** the converter builds a hazard marked complex
- **THEN** its entry reads `Complex` and carries its disable, reset and routine as plain text

### Requirement: One Book, ORC Only

The pack MUST hold only items whose Foundry publication title is one of the GM
Core's source titles — "Starfinder Absalom Station" for the sheet kinds and
equipment, "Starfinder Alien Core" for the hazards — and whose licence is "ORC".

It MUST hold the content files `ancestry.json`, `heritage.json`,
`feature.json`, `feat.json`, `item.json` and `hazard.json`. A type the source
titles do not have — the book has no classes, backgrounds or spells — gets no
file.

An entry that refers to content from another book MUST keep that reference as
text only. The pack MUST NOT include the other book's entry.

#### Scenario: Player Core heritage

- **WHEN** Foundry records a heritage as from *Starfinder Player Core*
- **THEN** it is in `sf2e-player-core` and not in this pack

#### Scenario: Missing types

- **WHEN** the converter builds the pack
- **THEN** no `class.json`, `background.json` or `spell.json` is written,
  because the source titles have none of those

### Requirement: Converter Configuration Only

The converter's `sf2e` system configuration MUST gain the books `"Starfinder
Absalom Station": "sf2e-gm-core"` and `"Starfinder Alien Core":
"sf2e-gm-core"`, **after** "Starfinder Galactic Ancestries" in its `books`
map, and a `hazard_directory` of `alien-core-bestiary`.

The id-claiming, filtering and text-cleaning logic MUST NOT change, with the one
exception below. A pack built from more than one Foundry title has its rows
merged per kind before writing, so the later title's entries append to the
earlier title's rather than overwrite them.

#### Scenario: Book appended after Galactic Ancestries

- **WHEN** all Starfinder books are built in one run
- **THEN** the three earlier books' ids are unchanged, and the new book's
  clashes take a type suffix

### Requirement: Combined Build With Stable Ids

The Starfinder packs MUST be generated in one converter run over every book in
the `books` map, sharing one id namespace, so that:

- `sf2e-player-core`, `sf2e-tech-core` and `sf2e-galactic-ancestries` keep every
  id they have today;
- an id in this pack that clashes with an existing Starfinder id of another type
  takes that type as a suffix.

Regenerating the three earlier packs in that run MUST produce their content
files byte-identical to the ones committed before this change. A pack built on
its own with `--book` MUST NOT be committed, because its suffixes can differ.

#### Scenario: Starfinder regression gate

- **WHEN** the converter regenerates all Starfinder books from the same Foundry checkout
- **THEN** the three earlier packs' content files are byte-identical to the committed ones

#### Scenario: Name clash between the two source titles

- **WHEN** Absalom Station and Alien Core both carry an item of the same name
- **THEN** the first keeps the plain id and the second takes the `-item` suffix

### Requirement: Rules Text Only Under Reserved Material

The pack MUST apply the `sf2e` Reserved Material denylist
(`scripts/foundry-pf2e/reserved/sf2e.txt`, read together with `reserved/pf2e.txt`)
as `sf2e-player-core` does: it drops entries named after the setting, takes the
phrase naming the setting out of a rule sentence, and leaves out an entry whose
rule the setting scopes.

Before publication, a reviewer MUST read the generated pack for setting names the
denylist misses. A term added to the denylist MUST still leave the three earlier
packs byte-identical.

The pack README MUST list every entry it drops, with the reason the converter
gives.

#### Scenario: Setting-named entry

- **WHEN** the converter meets an item named after a reserved term
- **THEN** it is not written to the pack, and the README lists it as omitted

### Requirement: Pack README

The pack MUST have a `README.md` in the form of `sf2e-galactic-ancestries`'s,
holding:

- a table of entries per content file;
- where the content comes from, with the sparse-checkout and converter commands
  that regenerate **all** Starfinder packs together, and the Foundry commit used;
- a note that the `item` and `hazard` reference types need Grimoire **1.12.0 or
  later** to show in the Compendium;
- the rules-text-only policy and the dropped entries;
- the licence section.

#### Scenario: Regenerating from the README

- **WHEN** a maintainer follows the README's commands on the recorded Foundry commit
- **THEN** all Starfinder packs are regenerated with no diff

### Requirement: Catalogue Registration

The change MUST:

- regenerate and commit `content-packs/index.json`;
- add the pack to the tables in `content-packs/README.md`,
  `character-sheets/README.md` (the `starfinder-2e` row's content pack column)
  and the repository's `README.md`.

The `validate` and `grimoire-contract` CI jobs MUST pass.

#### Scenario: Contract job

- **WHEN** the PR adding the pack runs CI
- **THEN** `validate` and `grimoire-contract` both pass

### Requirement: Error Handling Standards

The converter MUST keep SPEC-0003 "Error Handling Standards" for the new books.
If the checkout has no ORC items for a source title, the converter MUST exit
non-zero naming the book, and MUST write no pack files.

#### Scenario: Publication title renamed

- **WHEN** a future Foundry release records the book under a different title
- **THEN** the converter exits non-zero naming the title, and leaves every committed pack untouched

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
file. The largest file, `item.json` at 96 entries, is well within that. No
deviation.

### CSRF Protection

There are no forms or state-changing endpoints. No deviation.

### Redirect Validation

Only `https:` URLs are used in `_meta.json`. No deviation.