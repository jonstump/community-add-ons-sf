---
status: draft
date: 2026-12-13
implements: [ADR-0006]
requires: [SPEC-0003]
---

# SPEC-0010: Starfinder Galactic Ancestries Content Pack

## Graph Edges

- **Implements:** [ADR-0006](../../../adrs/ADR-0006-starfinder-2e-content-packs-per-orc-rulebook.md) — one pack per player-facing SF2E ORC rulebook, starting with *Starfinder Galactic Ancestries*
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md) — reuses its shared Foundry converter, its one-book pack pattern, and its one id namespace per converter run

## Overview

This spec adds `sf2e-galactic-ancestries`, a content pack for the `starfinder-2e`
sheet. It holds the ancestries, heritages, ancestry features and feats that
*Starfinder Galactic Ancestries* publishes under the ORC License. The data is
converted from Foundry VTT's pf2e system by the existing
`scripts/foundry-pf2e/import_pf2e.py`. This is the first Starfinder pack under
ADR-0006, and the third book in the `sf2e` books map after Player Core and Tech
Core.

A dry run on 2026-12-13, with the converter as synced from upstream in PR 82 and
against Foundry commit `6b1bc5fd0` (2026-12-02), produced:

| Type | Entries | Notes |
|---|---|---|
| Ancestry | 28 | Bantrid to Worlanisi, including Starfinder's dwarf, elf, gnome, goblin, halfling, leshy and orc |
| Heritage | 159 | Heritages for those ancestries, plus the Versatile ones |
| Feature | 28 | Ancestry features |
| Feat | 748 | Ancestry, general and skill feats |

The book has no classes, backgrounds or spells, so the pack holds four content
files, not seven. A Reserved Material review of the generated text added the
setting terms the two earlier books did not use — planet and place names such as
Apostae and Izalraan, the peoples and factions of the new ancestries, and the
deities Yaraesa, Kadrical and Hylax — to `reserved/sf2e.txt`. That review left
seventy-five entries out, listed in the pack README.

Out of scope:

- the `starfinder-2e` sheet itself, which stays unchanged;
- every other Starfinder book;
- the GM-side books, which ADR-0007 decides;
- equipment, which the sheet keeps as lists the player fills.

## Requirements

### Requirement: Pack Identity

The pack MUST be published as `content-packs/sf2e-galactic-ancestries/`. Its
`_meta.json` MUST set:

- `"pack_id": "sf2e-galactic-ancestries"`;
- `"schema_id": "starfinder-2e"`;
- `"name": "Starfinder Galactic Ancestries"`;
- an initial `"version": "1.0.0"`;
- `"license": "ORC"`;
- `"license_url": "https://paizo.com/orclicense"`;
- `"source_url": "https://github.com/foundryvtt/pf2e"`.

Its description MUST say that it holds ORC-licensed content from that one book
only, in the form `sf2e-player-core` uses.

#### Scenario: Pack published

- **WHEN** `python3 scripts/build_index.py` runs after the pack is added
- **THEN** `content-packs/index.json` lists `sf2e-galactic-ancestries` for the
  `starfinder-2e` sheet, and the build reports no errors

### Requirement: Attribution From the Book

The pack's `attribution` MUST follow the structure of `sf2e-player-core`'s, in
this order:

1. Paizo's ORC Notice;
2. the book's own Attribution line and then its copyright line and authors;
3. the Reserved Material disclaimer;
4. the Foundry Apache-2.0 provenance sentence.

The copyright line and authors MUST be copied word for word from the ORC notice
printed in the owner's copy of *Starfinder Galactic Ancestries*. They MUST NOT
come from memory, from Foundry, or from a third-party listing. The pack README
MUST record that the wording came from the book's ORC notice, and the date it was
copied.

#### Scenario: Attribution not from the book

- **WHEN** the authors list was taken from somewhere other than the book's ORC notice
- **THEN** the change does not meet this spec

### Requirement: One Book, ORC Only

The pack MUST hold only items whose Foundry `system.publication.title` is
"Starfinder Galactic Ancestries" and whose `system.publication.license` is "ORC".

It MUST hold the content files `ancestry.json`, `heritage.json`, `feature.json`
and `feat.json`. Every property they carry MUST be one the `starfinder-2e` sheet
already declares, so the sheet needs no change.

A feat, heritage or ancestry feature that refers to content from another book
MUST keep that reference as text only, such as a prerequisite or an ancestry
name. The pack MUST NOT include the other book's entry.

#### Scenario: Player Core heritage

- **WHEN** Foundry records a heritage as from *Starfinder Player Core*
- **THEN** it is in `sf2e-player-core` and not in this pack

#### Scenario: Cross-book prerequisite

- **WHEN** a Galactic Ancestries feat lists a Player Core feat as its prerequisite
- **THEN** the feat is in this pack, with the prerequisite as text, and nothing from Player Core is copied into it

### Requirement: Converter Configuration Only

The converter's `sf2e` system configuration MUST gain the book
`"Starfinder Galactic Ancestries": "sf2e-galactic-ancestries"`, **after**
"Starfinder Tech Core" in its `books` map.

The id-claiming, filtering and text-cleaning logic MUST NOT change, with the one
exception below.

A type the book does not have gets no file, rather than an empty one. The book
has no classes, backgrounds or spells, so its pack holds four content files and
not seven. This leaves the existing packs unchanged, because they have every
type.

#### Scenario: Sorcerer tradition

- **WHEN** the converter builds the pack
- **THEN** no `class.json`, `background.json` or `spell.json` is written for it, because the book has none of those

#### Scenario: Book appended after Tech Core

- **WHEN** all three Starfinder books are built in one run
- **THEN** Tech Core's ids are unchanged, and the new book's clashes take a type suffix

### Requirement: Combined Build With Stable Ids

The Starfinder packs MUST be generated in one converter run over every book in
the `books` map, sharing one id namespace, so that:

- `sf2e-player-core` and `sf2e-tech-core` keep every id they have today;
- an id in this pack that clashes with an existing Starfinder id of another type
  takes that type as a suffix.

Regenerating `sf2e-player-core` and `sf2e-tech-core` in that run MUST produce
content files byte-identical to the ones committed before this change. A pack
built on its own with `--book` MUST NOT be committed, because its suffixes can
differ. The converter MUST print a warning to stderr when `--book` is used.
Nothing in the build checks ids across packs any more (SPEC-0002 "Unique
Permanent Ids"), so this rule and the byte-identical gate are what keep ids
stable.

#### Scenario: Starfinder regression gate

- **WHEN** the converter regenerates all Starfinder books from the same Foundry checkout
- **THEN** `sf2e-player-core` and `sf2e-tech-core`'s content files are byte-identical to the committed ones

#### Scenario: Name clash across books

- **WHEN** Player Core has the Prehensile Tail feat and this book has the Prehensile Tail ancestry feature
- **THEN** Player Core's feat keeps `prehensile-tail`, and this book's feature takes `prehensile-tail-feature`

### Requirement: Rules Text Only Under Reserved Material

The pack MUST apply the `sf2e` Reserved Material denylist
(`scripts/foundry-pf2e/reserved/sf2e.txt`, read together with
`reserved/pf2e.txt`) as `sf2e-player-core` does: it drops entries named after the
setting, takes the phrase naming the setting out of a rule sentence, and leaves
out an entry whose rule the setting scopes.

Before publication, a reviewer MUST read the generated pack for setting names the
denylist misses, such as deities, places and organisations. A term added to the
denylist MUST still leave `sf2e-player-core` and `sf2e-tech-core` byte-identical.
If it does not, the change MUST be raised as its own update to that pack, not
folded in.

The pack README MUST list every entry it drops, with the reason the converter
gives ("named Apostae", "rule names Gap", "requires Proudhome Pahtra").

#### Scenario: Setting-named heritage

- **WHEN** the converter meets the heritage "Apostae Delver Orc"
- **THEN** it is not written to the pack, and the README lists it as omitted

### Requirement: Pack README

The pack MUST have a `README.md` in the form of `sf2e-player-core`'s, holding:

- a table of entries per content file;
- where the content comes from, with the sparse-checkout and converter commands
  that regenerate **all** Starfinder packs together, and the Foundry commit used;
- the rules-text-only policy and the dropped entries;
- the licence section.

#### Scenario: Regenerating from the README

- **WHEN** a maintainer follows the README's commands on the recorded Foundry commit
- **THEN** all three Starfinder packs are regenerated with no diff

### Requirement: Character Acceptance

Before the upstream PR, the owner's Galactic Ancestries character MUST be built on
the `starfinder-2e` sheet from this pack. Its ancestry, heritage, ancestry
features and feats MUST be picked from the catalog, and the sheet MUST show no
warning caused by the pack's data.

#### Scenario: Owner's character

- **WHEN** the owner builds their character with the pack installed
- **THEN** every Galactic Ancestries pick resolves from the catalog, and the auto-filled values (hit points, boosts, languages, speeds) match the book

### Requirement: Catalogue Registration

The change MUST:

- regenerate and commit `content-packs/index.json`;
- add the pack to the tables in `content-packs/README.md`,
  `character-sheets/README.md` (the `starfinder-2e` row's content pack column)
  and the repository's `README.md`.

The `validate` and `grimoire-contract` CI jobs MUST pass. Per ADR-0006, the pack
goes upstream as a single PR on its own, separate from the Pathfinder packs, with
the fork-only files stripped.

#### Scenario: Contract job

- **WHEN** the PR adding the pack runs CI
- **THEN** `validate` and `grimoire-contract` both pass

### Requirement: Error Handling Standards

The converter MUST keep SPEC-0003 "Error Handling Standards" for the new book. If
the checkout has no Galactic Ancestries ORC items (a wrong checkout, or a renamed
publication title), the converter MUST exit non-zero naming the book, and MUST
write no pack files, including for Player Core and Tech Core.

#### Scenario: Publication title renamed

- **WHEN** a future Foundry release records the book under a different title
- **THEN** the converter exits non-zero naming "Starfinder Galactic Ancestries", and leaves every committed pack untouched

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
file. The largest file, `feat.json` at about 750 entries, is well within that. No
deviation.

### CSRF Protection

There are no forms or state-changing endpoints. No deviation.

### Redirect Validation

Only `https:` URLs are used in `_meta.json`. No deviation.