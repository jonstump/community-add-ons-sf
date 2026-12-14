---
status: draft
date: 2026-12-14
implements: [ADR-0007]
requires: [SPEC-0003]
---

# SPEC-0012: Starfinder Alien Core Content Pack

## Graph Edges

- **Implements:** [ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md) — the GM-side creature step: a book's bestiary becomes a read-only Compendium reference pack, declaring its own `creature` content type
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md) — reuses its shared Foundry converter, its one-id-namespace-per-run rule, and its Reserved Material denylist
- **Follows:** [SPEC-0011](../sf2e-gm-core/spec.md) — the GM Core pack, which established the `hazard` type and the two-titles-one-pack merge this pack builds on

## Overview

This spec adds `sf2e-alien-core`, a content pack for the `starfinder-2e` sheet,
and with it the `creature` reference type ADR-0007's third step introduces. The
pack holds *Starfinder Alien Core*'s creatures - the system's bestiary -
converted from Foundry VTT's pf2e system by the existing
`scripts/foundry-pf2e/import_pf2e.py`. It is the fifth book in the `sf2e` books
map, appended after the four the map already claims.

Unlike the player packs, whose types the `starfinder-2e` sheet declares, this
pack declares a content type of its own in `_meta.json`: `creature` for the
statblocks. Grimoire shows it, read-only, in the Starfinder Compendium tab on
1.12.0 or later. The sheet is untouched. The Compendium records and does the
arithmetic - it does not roll or apply the statblock (SPEC-0001 "Record and
Arithmetic, Not Procedure").

Foundry stats the book's creatures as `npc` documents in its
`alien-core-bestiary` directory, the same directory that holds the system's
hazards. A creature keeps its publication at `system.details.publication` and
its level and languages under `system.details`, and its Strikes, actions and
spells ride in the top-level `items` array.

*Starfinder Alien Core* feeds two packs from the one build: its gear, feats and
the system's hazards join `sf2e-gm-core` as they always have, and its
creatures form `sf2e-alien-core`. The converter gains a `creature_packs` map
that routes a book's creature rows to a pack of their own, appended after the
packs the books already feed.

A build on 2026-12-14 against Foundry commit `6b1bc5fd0` produced:

| Type | Entries | Notes |
|---|---|---|
| Creature | 194 | The book's bestiary, from level -1 to 22 |

The book's creatures are all Foundry `npc` documents, so the pack holds one
content file. A Reserved Material review of the generated text added the
setting terms this book's creatures use - the planet Aballon, the planet and
its government Jinsul, the ooze-thing and its home Ukulam and Elindrae, and
the Dominion of the Black - to `reserved/sf2e.txt`. That review left forty-nine
entries out, listed in the pack README.

Out of scope:

- the `starfinder-2e` sheet itself, which stays unchanged;
- the Pathfinder GM Core pack, which ADR-0007 sequences separately;
- linking a creature to the spells or items it carries; cross-references stay
  text, as in the core packs.

## Requirements

### Requirement: Pack Identity

The pack MUST be published as `content-packs/sf2e-alien-core/`. Its `_meta.json`
MUST set:

- `"pack_id": "sf2e-alien-core"`;
- `"schema_id": "starfinder-2e"`;
- `"name": "Starfinder Alien Core"`;
- an initial `"version": "1.0.0"`;
- `"license": "ORC"`;
- `"license_url": "https://paizo.com/orclicense"`;
- `"source_url": "https://github.com/foundryvtt/pf2e"`;
- `"source": "sf-alien-core"`.

Its description MUST say that it holds ORC-licensed content from that one book
only, in the form `sf2e-player-core` uses.

#### Scenario: Pack published

- **WHEN** `python3 scripts/build_index.py` runs after the pack is added
- **THEN** `content-packs/index.json` lists `sf2e-alien-core` for the
  `starfinder-2e` sheet, and the build reports no errors

### Requirement: Attribution From the Book

The pack's `attribution` MUST follow the structure of `sf2e-gm-core`'s, in this
order:

1. Paizo's ORC Notice;
2. the book's own Attribution line and then its copyright line and authors;
3. the Reserved Material disclaimer;
4. the Foundry Apache-2.0 provenance sentence.

The copyright line and authors MUST be copied word for word from the ORC notice
printed on page 222 of the owner's copy of *Starfinder Alien Core*: "Starfinder
Alien Core © 2025 Paizo Inc. Authors: Kate Baker, … and Basil Wright." They MUST
NOT come from memory, from Foundry, or from a third-party listing. The pack
README MUST record that the wording came from the book's ORC notice, and the
date it was copied.

#### Scenario: Attribution not from the book

- **WHEN** the authors list was taken from somewhere other than the book's ORC notice
- **THEN** the change does not meet this spec

### Requirement: The creature content type

The pack declares a `creature` content type in `_meta.json`, shaped like a
sheet content type and like `dnd-5e-srd`'s `monster` type. It holds at least
the fields ADR-0007 names for a statblock - name, size, abilities, Armor
Class, Hit Points, speed, saves, Perception and senses, skills, and the
statblock prose - and MUST declare every property an entry carries. A
creature's publication sits at `system.details.publication`, and its level and
languages under `system.details`. The converter writes:

| Field | Type | From Foundry |
|---|---|---|
| `name` | text | the creature's name |
| `level` | number | `system.details.level.value` |
| `size` | text | `system.traits.size.value` read through the size table |
| `traits` | text | `system.traits.value`, setting-named traits left out |
| `rarity` | text | `system.traits.rarity` |
| `ac` | text | `system.attributes.ac.value` |
| `hp` | number | `system.attributes.hp.value` |
| `hardness` | number | `system.attributes.hardness.value`, 0 when the creature has none |
| `speed` | text | `system.attributes.speed.value` in feet, then its other speeds |
| `str_mod`, `dex_mod`, `con_mod`, `int_mod`, `wis_mod`, `cha_mod` | number | `system.abilities.<key>.mod` |
| `perception` | number | `system.perception.mod` |
| `senses` | text | `system.perception.senses` with their acuities and ranges |
| `initiative` | text | `system.initiative.statistic` |
| `saves` | text | Fortitude, Reflex and Will |
| `skills` | text | the creature's listed skills with their bases |
| `immunities` | text | `system.attributes.immunities` |
| `resistances` | text | `system.attributes.resistances`, with exceptions |
| `weaknesses` | text | `system.attributes.weaknesses`, with exceptions |
| `languages` | text | `system.details.languages.value`, setting-named languages left out |
| `description` | textarea | `system.details.publicNotes`, rules text only, with the creature's own items folded in below, each under its name |

A creature whose prose comes out empty is described by its level, size and
traits instead, so every kept entry carries a description.

`creature` MUST NOT be a name the `starfinder-2e` sheet declares, so the sheet
wins no clash; the sheet declares ancestry, heritage, background, class,
feature, feat and spell.

#### Scenario: A statted creature

- **WHEN** the converter builds a creature
- **THEN** its entry carries its numbers as fields and its Strikes, actions
  and spells folded into its description as plain paragraphs

### Requirement: One Book, ORC Only

The pack MUST hold only items whose Foundry publication title is "Starfinder
Alien Core" and whose licence is "ORC".

It MUST hold the content file `creature.json`. A type the book does not have
in its bestiary - the bestiary holds `npc` documents and hazards - gets no
file from this pack; the book's equipment, feats and hazards feed
`sf2e-gm-core`, as SPEC-0011 established.

An entry that refers to content from another book MUST keep that reference as
text only. The pack MUST NOT include the other book's entry.

#### Scenario: A spell a creature knows

- **WHEN** a creature's entry lists a spell from another book
- **THEN** the spell's name and text ride in the creature's description, and
  the spell is not a separate entry of this pack

### Requirement: Converter Configuration Only

The converter's `sf2e` system configuration MUST gain a `creature_directory`
of `alien-core-bestiary` - the same directory that holds the system's hazards -
and a `creature_packs` map claiming `"Starfinder Alien Core":
"sf2e-alien-core"`, **after** "Starfinder Galactic Ancestries" in the claim
order the `books` map already establishes. The id-claiming, filtering and
text-cleaning logic MUST NOT change, with the one exception below.

A book whose title appears in `creature_packs` has its creature rows routed to
that pack while every other kind keeps feeding the book's own pack; the
creature pack is appended after the packs the books already feed, so no
earlier pack's ids move.

#### Scenario: Book appended after the GM Core

- **WHEN** all Starfinder books are built in one run
- **THEN** the four earlier packs' ids are unchanged, and a creature-name
  clash with an earlier entry takes the `-creature` suffix

### Requirement: Combined Build With Stable Ids

The Starfinder packs MUST be generated in one converter run over every book in
the `books` map, sharing one id namespace, so that:

- `sf2e-player-core`, `sf2e-tech-core`, `sf2e-galactic-ancestries` and
  `sf2e-gm-core` keep every id they have today;
- an id in this pack that clashes with an existing Starfinder id takes that
  type as a suffix.

Regenerating the four earlier packs in that run MUST produce their content
files byte-identical to the ones committed before this change. A pack built on
its own with `--book` MUST NOT be committed, because its suffixes can differ.

#### Scenario: Starfinder regression gate

- **WHEN** the converter regenerates all Starfinder books from the same Foundry checkout
- **THEN** the four earlier packs' content files are byte-identical to the committed ones

#### Scenario: The book feeds two packs

- **WHEN** the converter builds "Starfinder Alien Core"
- **THEN** its gear, feats and hazards land in `sf2e-gm-core` and its
  creatures land in `sf2e-alien-core`, in the one run

### Requirement: Rules Text Only Under Reserved Material

The pack MUST apply the `sf2e` Reserved Material denylist
(`scripts/foundry-pf2e/reserved/sf2e.txt`, read together with `reserved/pf2e.txt`)
as `sf2e-player-core` does: it drops entries named after the setting, takes the
phrase naming the setting out of a rule sentence, and leaves out an entry whose
rule the setting scopes. Creatures and NPCs named after the setting are
Reserved Material and are dropped.

Before publication, a reviewer MUST read the generated pack for setting names the
denylist misses. A term added to the denylist MUST still leave the four earlier
packs byte-identical.

The pack README MUST list every entry it drops, with the reason the converter
gives.

#### Scenario: Setting-named creature

- **WHEN** the converter meets a creature named after a reserved term
- **THEN** it is not written to the pack, and the README lists it as omitted

### Requirement: Pack README

The pack MUST have a `README.md` in the form of `sf2e-galactic-ancestries`'s,
holding:

- a table of entries per content file;
- where the content comes from, with the sparse-checkout and converter commands
  that regenerate **all** Starfinder packs together, and the Foundry commit used;
- a note that the `creature` reference type needs Grimoire **1.12.0 or later**
  to show in the Compendium;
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

The converter MUST keep SPEC-0003 "Error Handling Standards" for the new book.
If the checkout has no ORC items for the source title, the converter MUST exit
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
file. The only file, `creature.json` at 194 entries, is well within that. No
deviation.

### CSRF Protection

There are no forms or state-changing endpoints. No deviation.

### Redirect Validation

Only `https:` URLs are used in `_meta.json`. No deviation.