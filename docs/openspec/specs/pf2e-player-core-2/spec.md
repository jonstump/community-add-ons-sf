---
status: draft
date: 2026-12-08
implements: [ADR-0005]
requires: [SPEC-0003]
---

# SPEC-0009: Pathfinder Player Core 2 Content Pack

## Graph Edges

- **Implements:** [ADR-0005](../../../adrs/ADR-0005-pathfinder-2e-content-packs-per-orc-rulebook.md) — one pack per ORC rulebook, starting with Player Core 2
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md) — reuses its shared Foundry converter, its one-book pack pattern, and its one id namespace per converter run

## Overview

This spec adds `pf2e-player-core-2`, a content pack for the upstream
`pathfinder-2e` sheet. It holds the ancestries, heritages, backgrounds,
classes, class features, feats and spells that *Pathfinder Player Core 2*
publishes under the ORC License. The data is converted from Foundry VTT's
pf2e system by the existing `scripts/foundry-pf2e/import_pf2e.py`. This is the
first pack under ADR-0005.

A dry run on 2026-12-13, with the converter as synced from upstream in PR 82
and against Foundry commit `6b1bc5fd0` (2026-12-02), produced:

| Type | Entries | Notes |
|---|---|---|
| Ancestry | 8 | Catfolk, Hobgoblin, Kholo, Kobold, Lizardfolk, Ratfolk, Tengu, Tripkee |
| Heritage | 56 | 53 for those ancestries, plus 3 Versatile |
| Background | 23 | |
| Class | 8 | Alchemist, Barbarian, Champion, Investigator, Monk, Oracle, Sorcerer, Swashbuckler |
| Feature | 185 | |
| Feat | 967 | |
| Spell | 169 | |

The Reserved Material filter left out four entries: the feats Boneyard's Call
(named after the Boneyard) and Duskwalker Lore, the Stormtossed Tengu heritage
and the spell Astral Projection. The last three have rules that the setting
scopes (the Boneyard, Hei Feng, the Astral Plane), so they could not be kept
with the phrase removed. The first dry run, on 2026-12-08 with the fork's
earlier converter, dropped only Boneyard's Call and counted 57 heritages, 968
feats and 170 spells.

Out of scope:

- the `pathfinder-2e` sheet itself, which stays unchanged;
- every other book;
- equipment, which the sheet keeps as lists the player fills.

## Requirements

### Requirement: Pack Identity

The pack MUST be published as `content-packs/pf2e-player-core-2/`. Its
`_meta.json` MUST set:

- `"pack_id": "pf2e-player-core-2"`;
- `"schema_id": "pathfinder-2e"`;
- `"name": "Pathfinder Player Core 2"`;
- an initial `"version": "1.0.0"`;
- `"license": "ORC"`;
- `"license_url": "https://paizo.com/orclicense"`;
- `"source_url": "https://github.com/foundryvtt/pf2e"`.

Its description MUST say that it holds ORC-licensed content from that one book
only, in the form `pf2e-player-core` uses.

#### Scenario: Pack published

- **WHEN** `python3 scripts/build_index.py` runs after the pack is added
- **THEN** `content-packs/index.json` lists `pf2e-player-core-2` for the `pathfinder-2e` sheet, and the build reports no errors

### Requirement: Attribution From the Book

The pack's `attribution` MUST follow the structure of `pf2e-player-core`'s,
in this order:

1. Paizo's ORC Notice;
2. "Attribution: This product is based on the following Licensed Material:"
   and then Player Core 2's copyright line, designers and authors;
3. the Reserved Material disclaimer;
4. the Foundry Apache-2.0 provenance sentence.

The copyright line, designers and authors MUST be copied word for word from
the ORC notice printed in the owner's copy of *Pathfinder Player Core 2*. They
MUST NOT come from memory, from Foundry, or from a third-party listing. The
pack README MUST record that the wording came from the book's ORC notice, and
the date it was copied.

#### Scenario: Attribution not from the book

- **WHEN** the authors list was taken from somewhere other than the book's ORC notice
- **THEN** the change does not meet this spec

### Requirement: One Book, ORC Only

The pack MUST hold only items whose Foundry `system.publication.title` is
"Pathfinder Player Core 2" and whose `system.publication.license` is "ORC".

It MUST hold the content files `ancestry.json`, `heritage.json`,
`background.json`, `class.json`, `feature.json`, `feat.json` and `spell.json`.
Every property they carry MUST be one the `pathfinder-2e` sheet already
declares, so the sheet needs no change.

A feat, heritage or archetype that refers to content from another book MUST
keep that reference as text only, such as a prerequisite or an ancestry
name. The pack MUST NOT include the other book's entry.

#### Scenario: Player Core heritage

- **WHEN** Foundry records a heritage as from *Pathfinder Player Core*
- **THEN** it is in `pf2e-player-core` and not in this pack

#### Scenario: Cross-book prerequisite

- **WHEN** a Player Core 2 feat lists a Player Core feat as its prerequisite
- **THEN** the feat is in this pack, with the prerequisite as text, and nothing from Player Core is copied into it

### Requirement: Converter Configuration Only

The converter's `pf2e` system configuration MUST gain the book
`"Pathfinder Player Core 2": "pf2e-player-core-2"`, **after** "Pathfinder
Player Core" in its `books` map.

The class tradition settings MUST give:

| Class | Tradition |
|---|---|
| Oracle | Divine |
| Champion | Divine, for its devotion spells |
| Sorcerer | Chosen; its class description says the tradition comes from the bloodline |

The tradition fallback text MUST become per class. A Sorcerer's description
MUST read "your bloodline's", and a Witch's MUST still read "your patron's".
The id-claiming, filtering and text-cleaning logic MUST NOT change.

#### Scenario: Sorcerer tradition

- **WHEN** a player picks Sorcerer
- **THEN** the spell tradition is left for the player to choose, and the class description says the tradition comes from the bloodline, not a patron

#### Scenario: Oracle tradition

- **WHEN** a player picks Oracle
- **THEN** the spell tradition is filled with Divine

### Requirement: Combined Build With Stable Ids

The PF2E packs MUST be generated in one converter run over every book in the
`books` map, sharing one id namespace, so that:

- `pf2e-player-core` keeps every id it has today;
- an id in this pack that clashes with a Player Core id of another type takes
  that type as a suffix (the dry run had 11, such as `reactive-strike-feat`).

Regenerating `pf2e-player-core` in that run MUST produce content files
byte-identical to the ones committed before this change. A pack built on its
own with `--book` MUST NOT be committed, because its suffixes can differ. The
converter MUST print a warning to stderr when `--book` is used.
Nothing in the build checks ids across packs any more (SPEC-0002 "Unique
Permanent Ids"), so this rule and the byte-identical gate are what keep ids
stable.

#### Scenario: Player Core regression gate

- **WHEN** the converter regenerates all PF2E books from the same Foundry checkout
- **THEN** `pf2e-player-core`'s content files are byte-identical to the committed ones

#### Scenario: Name clash across books

- **WHEN** Player Core has the Reactive Strike class feature and Player Core 2 has a Reactive Strike feat
- **THEN** the feature keeps `reactive-strike` and the feat gets `reactive-strike-feat`

### Requirement: Rules Text Only Under Reserved Material

The pack MUST apply the `pf2e` Reserved Material denylist
(`scripts/foundry-pf2e/reserved/pf2e.txt`) as `pf2e-player-core` does: it
drops entries named after the setting, takes the phrase naming the setting
out of a rule sentence, and leaves out an entry whose rule the setting scopes.

Before publication, a reviewer MUST read the generated pack for setting names
the denylist misses, such as deities, places and organisations. A term added
to the denylist MUST still leave `pf2e-player-core` byte-identical. If it does
not, the change MUST be raised as its own update to that pack, not folded in.

The pack README MUST list every entry it drops, with the reason the converter
gives ("named Boneyard", "rule names Hei Feng"). As of the dry run, that is
Boneyard's Call, Duskwalker Lore, Stormtossed Tengu and Astral Projection.

#### Scenario: Setting-named feat

- **WHEN** the converter meets the Player Core 2 feat "Boneyard's Call"
- **THEN** it is not written to the pack, and the README lists it as omitted

### Requirement: Pack README

The pack MUST have a `README.md` in the form of `pf2e-player-core`'s, holding:

- a table of entries per content file;
- where the content comes from, with the sparse-checkout and converter
  commands that regenerate **all** PF2E packs together, and the Foundry commit
  used;
- the rules-text-only policy and the dropped entries;
- the licence section.

#### Scenario: Regenerating from the README

- **WHEN** a maintainer follows the README's commands on the recorded Foundry commit
- **THEN** both PF2E packs are regenerated with no diff

### Requirement: Character Acceptance

Before the upstream PR, the owner's Player Core 2 character MUST be built on
the `pathfinder-2e` sheet from this pack. Its class, ancestry, heritage,
background, feats and spells MUST be picked from the catalog, and the sheet
MUST show no warning caused by the pack's data.

#### Scenario: Owner's character

- **WHEN** the owner builds their character with the pack installed
- **THEN** every Player Core 2 pick resolves from the catalog, and the auto-filled values (hit points, key attribute, proficiencies, trained skills) match the book

### Requirement: Catalogue Registration

The change MUST:

- regenerate and commit `content-packs/index.json`;
- add the pack to the tables in `content-packs/README.md`,
  `character-sheets/README.md` (the `pathfinder-2e` row's content pack column)
  and the repository's `README.md`.

The `validate` and `grimoire-contract` CI jobs MUST pass. Per ADR-0005, the
pack goes upstream as a single PR on its own, separate from the Starfinder
PRs, with the fork-only files stripped.

#### Scenario: Contract job

- **WHEN** the PR adding the pack runs CI
- **THEN** `validate` and `grimoire-contract` both pass

### Requirement: Error Handling Standards

The converter MUST keep SPEC-0003 "Error Handling Standards" for the new
book. If the checkout has no Player Core 2 ORC items (a wrong checkout, or a
renamed publication title), the converter MUST exit non-zero naming the book,
and MUST write no pack files, including for Player Core.

#### Scenario: Publication title renamed

- **WHEN** a future Foundry release records the book under a different title
- **THEN** the converter exits non-zero naming "Pathfinder Player Core 2", and leaves every committed pack untouched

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

Per SPEC-0002 "Content Entries": at most 20,000 entries and 32 MiB per
content file. The largest file, `feat.json` at about 970 entries, is well
within that. No deviation.

### CSRF Protection

There are no forms or state-changing endpoints. No deviation.

### Redirect Validation

Only `https:` URLs are used in `_meta.json`. No deviation.
