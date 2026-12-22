---
status: draft
date: 2026-12-17
implements: [ADR-0007]
requires: [SPEC-0009, SPEC-0011]
---

# SPEC-0013: Pathfinder GM Core Content Pack

## Graph Edges

- **Implements:** [ADR-0007](../../../adrs/ADR-0007-gm-side-books-as-compendium-reference-packs.md) — the GM-side Pathfinder book becomes a read-only Compendium reference pack, and the player packs gain their equipment (ADR-0007 steps 1 and 2)
- **Requires:** [SPEC-0009](../pf2e-player-core-2/spec.md) — reuses the `pf2e` books map, its combined build and its regression gate
- **Requires:** [SPEC-0011](../sf2e-gm-core/spec.md) — reuses the `item` and `hazard` reference types and their builders

## Overview

This spec adds `pf2e-gm-core`, a content pack for the upstream `pathfinder-2e`
sheet, and is the first Pathfinder pack under ADR-0007. It holds *Pathfinder GM
Core*'s equipment, treasure and hazards, converted from Foundry VTT's pf2e
system by the existing `scripts/foundry-pf2e/import_pf2e.py`. It is the third
book in the `pf2e` books map, after Player Core and Player Core 2.

Like `sf2e-gm-core`, the pack declares its own `item` and `hazard` content types
in `_meta.json`, and Grimoire shows them, read-only, in the Pathfinder
Compendium tab on 1.12.0 or later. The `pathfinder-2e` sheet is untouched: it
declares ancestry, heritage, background, class, feature, feat and spell, and no
`item` or `hazard`.

In the same change, and as ADR-0007's first step requires, `pf2e-player-core-2`
gains an `item.json` of its own book's gear (Player Core's is built but withheld;
see "Player Packs Gain Their Equipment"), and the
`pf2e` packs move from Foundry commit `6b1bc5fd0` (2026-12-02) to `312d70f`
(2026-12-14).

Unlike Starfinder's, Foundry records a "Pathfinder GM Core" publication title,
so the pack is built from one title. At commit `312d70f` that title holds, under
ORC, before Reserved Material filtering:

| Foundry directory | Foundry type | Documents | Goes to |
|---|---|---|---|
| `equipment` | weapon, armor, shield, equipment, backpack, ammo, consumable | 609 | `item` |
| `equipment` | treasure | 148 | `item` |
| `hazards` | hazard | 32 | `hazard` |
| `spells` | spell | 1 | `spell` |
| `vehicles` | vehicle | 23 | out of scope |
| `actions`, `adventure-specific-actions` | action | 42 | out of scope |
| `*-effects` | effect | 79 | out of scope (Foundry automation, not rules text) |

A dry run of today's converter at `312d70f` built 221 items for Player Core and
283 for Player Core 2, kept every existing id in both packs, and changed the
text of five existing entries (see "Foundry Pin Moves to 312d70f").

Out of scope:

- the `pathfinder-2e` sheet itself, which stays unchanged;
- vehicles and GM Core's subsystem actions, which need content types of their own;
- *Monster Core* and *Monster Core 2*, which are SPEC-0014 and SPEC-0015;
- *NPC Core*, which ADR-0007 lists but which is not yet specified;
- the Starfinder packs, which stay on Foundry commit `6b1bc5fd0`.

## Requirements

### Requirement: Pack Identity

The pack MUST be published as `content-packs/pf2e-gm-core/`. Its `_meta.json`
MUST set:

- `"pack_id": "pf2e-gm-core"`;
- `"schema_id": "pathfinder-2e"`;
- `"name": "Pathfinder GM Core"`;
- an initial `"version": "1.0.0"`;
- `"license": "ORC"`;
- `"license_url": "https://paizo.com/orclicense"`;
- `"source_url": "https://github.com/foundryvtt/pf2e"`;
- `"source": "gm-core"`.

Its description MUST say that it holds ORC-licensed content from that one book
only, in the form `pf2e-player-core-2` uses.

#### Scenario: Pack published

- **WHEN** `python3 scripts/build_index.py` runs after the pack is added
- **THEN** `content-packs/index.json` lists `pf2e-gm-core` for the
  `pathfinder-2e` sheet, and the build reports no errors

### Requirement: Attribution From the Book

The pack's `attribution` MUST follow the structure of `pf2e-player-core-2`'s, in
this order:

1. Paizo's ORC Notice;
2. the book's own Attribution line and then its copyright line and authors;
3. the Reserved Material disclaimer;
4. the Foundry Apache-2.0 provenance sentence.

The copyright line and authors MUST be copied word for word from the ORC notice
printed in the owner's copy of *Pathfinder GM Core*. They MUST NOT come from
memory, from Foundry, or from a third-party listing. The pack README MUST record
the page the wording came from and the date it was copied.

#### Scenario: Attribution not from the book

- **WHEN** the authors list was taken from somewhere other than the book's ORC notice
- **THEN** the change does not meet this spec

### Requirement: Reference Types Reused From Starfinder

The pack MUST declare the `item` and `hazard` content types in `_meta.json` with
the same fields, types and Foundry sources SPEC-0011 "The item content type" and
"The hazard content type" define. The converter MUST build them with the same
builders. A player pack that gains `item.json` MUST declare the same `item` type.

`item.category` MUST name the Foundry item type in words, as the Starfinder
packs do: `Treasure` for coins, art objects and gems, `Backpack` for containers.
A field an entry has no value for — usage, most often — is an empty string, not
omitted. A coin's `bulk` MUST read `1 per 1,000 coins`, because Foundry stores
the 1 that a thousand coins weigh and applies the thousand in code.

A price Foundry sets for a bundle MUST name the bundle's count, as SPEC-0011's
`price` row says: Arrows, `{"per": 10, "value": {"sp": 1}}` in Foundry, read
`1 sp per 10`, because the book prints "Arrows (10) 1 sp". A `per` of 1 or none
leaves the price alone.

`item` and `hazard` MUST NOT be names the `pathfinder-2e` sheet declares.

#### Scenario: A gem

- **WHEN** the converter builds a GM Core treasure entry
- **THEN** its entry reads category `Treasure`, carries its level and price, and
  carries every field the `item` type declares

#### Scenario: Ammunition sold by the bundle

- **WHEN** the converter builds Arrows, Bolts, Sling Bullets, Blowgun Darts, a
  Candle or Chalk
- **THEN** its `price` ends ` per 10` (or the bundle's own count)

#### Scenario: Same fields in both systems

- **WHEN** a reviewer compares `pf2e-gm-core`'s and `sf2e-gm-core`'s `content_types`
- **THEN** the `item` and `hazard` declarations are identical

### Requirement: One Book, ORC Only

The pack MUST hold only items whose Foundry publication title is "Pathfinder GM
Core" and whose licence is "ORC".

It MUST hold the content files `item.json`, `hazard.json` and `spell.json`. A
sheet type the book does not have gets no file. Vehicles, actions and effects
MUST NOT be written.

An entry that refers to content from another book MUST keep that reference as
text only. The pack MUST NOT include the other book's entry.

#### Scenario: A Player Core weapon

- **WHEN** Foundry records a weapon as from *Pathfinder Player Core*
- **THEN** it is in `pf2e-player-core`'s `item.json` and not in this pack

#### Scenario: A vehicle

- **WHEN** Foundry records a vehicle as from *Pathfinder GM Core*
- **THEN** no file of this pack holds it

### Requirement: Player Packs Gain Their Equipment

`pf2e-player-core-2` MUST gain an `item.json` holding its own book's ORC
equipment, and an `item` entry in its `_meta.json`'s `content_types`. No existing
entry or id MAY be removed or renamed by this addition.

`pf2e-player-core` MUST NOT gain an `item.json` while Grimoire's own contract test
(`backend/tests/test_pathfinder_pack.py` in Grimoire) holds that pack to exactly
the sheet's seven types. The converter MUST still build and claim Player Core's
equipment in the combined run, so its ids, and every later book's suffixes, stay
the same when the gear ships; it MUST withhold the file through a per-pack
`withheld_kinds` configuration, not by skipping the book's items.

Because their contents change, `pf2e-player-core-2`'s `version` MUST rise from
`1.0.0` to `1.1.0`, and `pf2e-player-core`'s from `1.0.1` to `1.0.2` for its
text changes, so Grimoire offers the update. `pf2e-player-core-2`'s README MUST
gain the `item` row in its entry table and the note that the type needs Grimoire
1.12.0 or later; `pf2e-player-core`'s README MUST say why its gear is withheld.

#### Scenario: Player Core 2 gear

- **WHEN** the converter builds all PF2E books
- **THEN** `pf2e-player-core-2/item.json` holds Player Core 2's weapons, armor and
  gear, and its other content files keep every id they had

#### Scenario: Player Core gear withheld

- **WHEN** the converter builds all PF2E books
- **THEN** no `pf2e-player-core/item.json` is written, and a GM Core item whose
  name matches a Player Core item still takes the `-item` suffix

### Requirement: Converter Configuration Only

The converter's `pf2e` system configuration MUST gain the book `"Pathfinder GM
Core": "pf2e-gm-core"`, **after** "Pathfinder Player Core 2" in its `books` map.
Its existing `hazard_directory` of `hazards` already covers the book's hazards.

The id-claiming, filtering and text-cleaning logic MUST NOT change, except where
"Foundry Pin Moves to 312d70f" requires a fix to keep rules text intact.

#### Scenario: Book appended after Player Core 2

- **WHEN** all PF2E books are built in one run
- **THEN** the two player packs' ids are unchanged, and a GM Core name that
  clashes with an earlier entry of another type takes that type as a suffix

### Requirement: Foundry Pin Moves to 312d70f

The `pf2e` packs MUST be regenerated from Foundry commit
`312d70f4b2800b9ecf99e4fafab164eb904ca72b`. The pin MUST be a commit of the public
repository, `https://github.com/foundryvtt/pf2e`, and the converter MUST refuse a
checkout whose `origin` is anything else, whose HEAD is on none of its branches,
or whose `packs/` or `static/lang` JSON differs from HEAD.

The move was first pinned to `b750770`, a commit of the owner's private fork of
Foundry that nobody else can check out. That commit is public `312d70f` with
starship commits on top; they add only starship strings to `static/lang/en.json`,
and every pack rebuilds byte-identical from `312d70f`, so the pin is `312d70f`.

The Starfinder packs MUST NOT be regenerated in this change and stay on
`6b1bc5fd0`.

Every id in the committed `pf2e-player-core` and `pf2e-player-core-2` MUST still
exist after the move, in the same content file. An entry whose text changes MUST
be listed in the PR description with the reason: Foundry's own errata, or a
converter fix. A change that loses rules text — a save turned empty, a heading
run into the body — MUST be fixed in the converter, or shown to match Foundry's
data, before the PR merges.

The move, made in #107, changed six entries. Five follow Foundry's own data:
Captivating Adoration, Fiery Body and Blister reword, Nature's Enmity's save
becomes `basic Reflex`, and Web's `defense` is empty because Foundry dropped its
single save for an Athletics-or-Reflex choice the text keeps. The sixth, Spell
Repertoire, gained its per-class rules text: Foundry writes it as
`@Localize[key]`, and the converter now reads it from `static/lang/en.json` and
`re-en.json` instead of spelling out the key ("Part One").

#### Scenario: Ids survive the move

- **WHEN** the PF2E packs are regenerated at `312d70f`
- **THEN** every id committed before the change is in the same file after it

#### Scenario: A source nobody else can check out

- **WHEN** the converter is run on a fork, a local-only commit or an edited checkout
- **THEN** it stops with an error naming the reason, and writes nothing

#### Scenario: Starfinder untouched

- **WHEN** the change is merged
- **THEN** no file under `content-packs/sf2e-*` differs from before

### Requirement: Combined Build With Stable Ids

The PF2E packs MUST be generated in one converter run over every book in the
`books` map, sharing one id namespace. Once the pin has moved, a second run at
`312d70f` MUST reproduce every PF2E pack byte-identical. A pack built on its own
with `--book` MUST NOT be committed, because its suffixes can differ.

#### Scenario: Regeneration is stable

- **WHEN** the converter regenerates all PF2E books twice from `312d70f`
- **THEN** the second run produces no diff

### Requirement: Rules Text Only Under Reserved Material

The pack MUST apply the `pf2e` Reserved Material denylist
(`scripts/foundry-pf2e/reserved/pf2e.txt`) as `pf2e-player-core-2` does: it drops
entries named after the setting, takes the phrase naming the setting out of a
rule sentence, and leaves out an entry whose rule the setting scopes. Named
relics, artifacts and deity-linked items are Reserved Material.

Before publication, a reviewer MUST read the generated pack for setting names the
denylist misses. A term added to the denylist MUST be checked against the two
player packs; if it changes their text, that change MUST be listed under "Foundry
Pin Moves to 312d70f".

Each README — this pack's and the two player packs' — MUST list every entry it
drops, with the reason the converter gives.

#### Scenario: A named artifact

- **WHEN** the converter meets an item named after a reserved term
- **THEN** it is not written to the pack, and the README lists it as omitted

### Requirement: Pack README

The pack MUST have a `README.md` in the form of `pf2e-player-core-2`'s, holding:

- a table of entries per content file;
- where the content comes from, with the sparse-checkout and converter commands
  that regenerate **all** PF2E packs together, the sparse-checkout list gaining
  `packs/pf2e/equipment` and `packs/pf2e/hazards`, and Foundry commit `312d70f`;
- a note that the `item` and `hazard` reference types need Grimoire **1.12.0 or
  later** to show in the Compendium;
- the rules-text-only policy and the dropped entries;
- the licence section.

The two player packs' READMEs MUST be updated to the same commands and commit.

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
If the checkout has no ORC items for "Pathfinder GM Core", the converter MUST
exit non-zero naming the book, and MUST write no pack files.

#### Scenario: Equipment directory missing from the sparse checkout

- **WHEN** the checkout lacks `packs/pf2e/equipment`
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
file. The largest file, `item.json` at under 760 entries, is well within that.
No deviation.

### CSRF Protection

There are no forms or state-changing endpoints. No deviation.

### Redirect Validation

Only `https:` URLs are used in `_meta.json`. No deviation.
