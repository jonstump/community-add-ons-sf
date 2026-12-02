---
status: draft
date: 2026-12-02
requires: [SPEC-0001, SPEC-0002]
---

# SPEC-0003: Starfinder 2E Character Sheet and Content Packs

## Graph Edges

- **Requires:** [SPEC-0001](../character-sheet-format/spec.md) — the `starfinder-2e` sheet is a character sheet in that format
- **Requires:** [SPEC-0002](../content-packs/spec.md) — the two SF2E packs and their converter follow the pack and converter rules

## Overview

Adds Starfinder Second Edition to the catalogue: a new `starfinder-2e`
character sheet, and two content packs generated from the Starfinder content
that Foundry VTT's pf2e system keeps under `packs/sf2e/` in
[foundryvtt/pf2e](https://github.com/foundryvtt/pf2e):

| Pack | Book | Classes | Other content (Foundry, 2026-12-02) |
| --- | --- | --- | --- |
| `sf2e-player-core` | *Starfinder Player Core* | Envoy, Mystic, Operative, Solarian, Soldier, Witchwarper | 10 ancestries, 45 heritages, 34 backgrounds, 119 class features, 543 feats, 154 spells |
| `sf2e-tech-core` | *Starfinder Tech Core* | Mechanic, Technomancer | 3 ancestries, 19 heritages, 16 backgrounds, 34 class features, 324 feats, 98 spells |

Starfinder 2E shares Pathfinder 2E's core arithmetic (proficiency ranks,
level-plus-proficiency, three saves, Perception, class and spell DCs, bulk), so
the sheet is adapted from `pathfinder-2e` and the packs are produced by
generalizing `scripts/foundry-pf2e/import_pf2e.py` rather than forking it. Both
games' content lives in the one upstream repository, so the converter stays in
`scripts/foundry-pf2e/`.

Out of scope here, each a later spec: an equipment catalog (weapons, armor and
gear stay player-filled lists, as on the PF2E sheet), a character importer
(Pathbuilder's SF2E export is unconfirmed), starships, and content from any
other Starfinder book.

## Requirements

### Requirement: Sheet Identity

The sheet MUST be published as `character-sheets/starfinder-2e/starfinder-2e.json`
with `"id": "starfinder-2e"`, `"system": "Starfinder 2e"`, an initial
`version` of `1.0.0`, `"license": "ORC"`, `license_url`
`https://paizo.com/orclicense`, and a short `attribution` naming the ORC License
and Paizo's Reserved Material, as `pathfinder-2e` does. The sheet MUST ship
`starfinder-2e.html`, `starfinder-2e.css`, `starfinder-2e.mobile.html` and
`starfinder-2e.mobile.css`, and a `README.md` recording the licence wording's
source and the sheet's design. The sheet MUST NOT reproduce Paizo artwork,
logos or the printed sheet's trade dress.

#### Scenario: Sheet published

- **WHEN** `python3 scripts/build_index.py` runs after the sheet is added
- **THEN** `character-sheets/index.json` lists `starfinder-2e` with a digest for the JSON and each of the four layout and stylesheet files, and the build reports no errors

### Requirement: Shared Second-Edition Arithmetic

The sheet MUST encode the second-edition conventions the `pathfinder-2e` sheet
uses, so that the two sheets, their packs and any future shared importer read
alike:

- attributes stored as modifiers, not scores;
- proficiency ranks stored as the numbers 0, 2, 4, 6, 8 (untrained to
  legendary) through `select` options, with level added only when the rank is
  above 0;
- skill ranks held as a ladder of four multiselects (`skills_trained`,
  `skills_expert`, `skills_master`, `skills_legendary`) drawn with `<g-tier>`;
- Fortitude, Reflex, Will, Perception, AC, class DC, spell attack and spell DC
  as computed values;
- hit points, dying, wounded and doomed, hero points, conditions, and bulk
  carried against `5 + strength`.

Values a pick supplies (size, speed, hit points, save and Perception ranks,
armor and weapon proficiencies, key attribute, spell tradition) MUST be
`default_from` fields the player can override, per SPEC-0001 "Defaults From
Picks".

#### Scenario: Trained save at level 5

- **WHEN** a level-5 character has Fortitude rank 2 (trained) and a Constitution modifier of +2
- **THEN** the sheet shows Fortitude +9

#### Scenario: Untrained skill

- **WHEN** a level-5 character is untrained in Piloting with a Dexterity modifier of +3
- **THEN** the sheet shows Piloting +3, without level added

### Requirement: Starfinder Skills

The sheet MUST offer exactly the eighteen Starfinder 2E skills: Acrobatics,
Arcana, Athletics, Computers, Crafting, Deception, Diplomacy, Intimidation,
Medicine, Nature, Occultism, Performance, Piloting, Religion, Society, Stealth,
Survival and Thievery. Computers MUST use Intelligence and Piloting MUST use
Dexterity. Every skill MUST appear in the options of all four rank
multiselects, have a computed modifier, and have a row in both layouts. The
sheet MUST also carry two Lore skills with a name and rank each, as
`pathfinder-2e` does.

#### Scenario: Class grants Computers

- **WHEN** a player picks a class whose `trained_skills` include Computers
- **THEN** Computers is added to `skills_trained` and its modifier includes level plus 2

### Requirement: Class Key Attribute and Spell Tradition

A class's key attribute and spell tradition MUST be filled from the picked
class when the class has exactly one, and MUST be left for the player to choose
when it has more than one. In Foundry's data Witchwarper offers Charisma or
Intelligence, and Mystic and Witchwarper take their tradition from a subclass
choice (a connection or a paradox), so for those classes the sheet MUST NOT
fill a value the player has not chosen. Technomancer's tradition is always
arcane; Foundry's class data does not record it, so the converter's tradition
map MUST supply it. A spellcaster's slots MUST follow its
`caster_level`, and the sheet MUST track focus points.

#### Scenario: Witchwarper key attribute

- **WHEN** a player picks Witchwarper
- **THEN** the key attribute is left unset with Charisma and Intelligence offered, and class DC uses whichever the player chooses

#### Scenario: Single-attribute class

- **WHEN** a player picks Soldier
- **THEN** the key attribute is filled with Constitution, marked auto

#### Scenario: Technomancer tradition

- **WHEN** a player picks Technomancer
- **THEN** the spell tradition is filled with Arcane, marked auto

### Requirement: Ranged Strikes and Gear

Strikes MUST be a `list` the player fills, with columns for name, attack
bonus, damage, range, ammunition (current and capacity), expend per attack,
and traits. Equipment MUST be a `list` with name, quantity, bulk and an
invested flag, and the sheet MUST total carried bulk from it. Money MUST be a
single `credits` number field, not Pathfinder's four coin fields. The phone
layout MUST present each strike as a card, not a wide table row.

#### Scenario: Recording a laser rifle

- **WHEN** a player adds a strike with range 60, capacity 20, expend 1
- **THEN** all three values are stored in the row and shown on both layouts

### Requirement: Content Types Matching the PF2E Sheet

The sheet MUST declare the content types `ancestry`, `heritage`, `background`,
`class`, `feature`, `feat` and `spell`, each with the same property names as
the `pathfinder-2e` sheet's type of the same name, extended only where
Starfinder data needs a property PF2E does not. Its `on_pick` rules MUST
follow the PF2E sheet's: an ancestry grants its features and fills hit points,
size, speed and languages; a background grants its skills, lore and skill
feat; a class grants its features, trained skills and proficiencies and asks
the player to choose its additional skills. The sheet MUST carry the PF2E
sheet's two warnings: a heritage that does not belong to the picked ancestry
(except Versatile heritages), and an attribute modifier above +4 at level 1.

#### Scenario: Mismatched heritage

- **WHEN** a player picks a vesk ancestry and a ysoki heritage
- **THEN** the sheet warns that the heritage does not belong to the ancestry, and the character still saves

### Requirement: Works Without Content

Every catalog field on the sheet MUST set `allow_freeform`, so a character can
be built with neither SF2E pack installed and so players can add entries the
packs leave out (Reserved Material, other books).

#### Scenario: Drift feat not in the pack

- **WHEN** a player wants Drift Hop, which the packs omit as setting material
- **THEN** they add it to their feats as a custom entry with its level and description

### Requirement: Layouts

The desktop layout MUST be organised as tabs following `pathfinder-2e`
(Character, Feats & Features, Spells, Gear & Notes). The phone layout MUST
follow SPEC-0001 "Phone Layout" with one-word tab titles (Main, Skills,
Combat, Feats, Spells, Gear, Bio, Notes, or close to it), and MUST place every
value the desktop layout shows. The spell tab MUST be hidden for characters
whose class casts no spells (`visible_if`).

#### Scenario: Non-caster

- **WHEN** a character's class is Soldier
- **THEN** neither layout shows the Spells tab, and every spell field remains reachable from All values

### Requirement: Two One-Book Packs

The content MUST be published as two packs, `content-packs/sf2e-player-core/`
and `content-packs/sf2e-tech-core/`, each with `"schema_id": "starfinder-2e"`,
`"license": "ORC"`, and an `attribution` reproducing Paizo's ORC notice and
that book's attribution verbatim, with the Reserved Material disclaimer and the
Foundry Apache-2.0 provenance as `pf2e-player-core` carries them. Each pack
MUST take only items whose Foundry `system.publication` records its book with
licence `ORC`. Each pack MUST hold the content files `ancestry.json`,
`heritage.json`, `background.json`, `class.json`, `feature.json`, `feat.json`
and `spell.json`, and a README in the form of `pf2e-player-core`'s.

#### Scenario: Item from another book

- **WHEN** Foundry records a heritage as from *Starfinder Galactic Ancestries*
- **THEN** it is in neither pack

#### Scenario: Tech Core class

- **WHEN** both packs are installed
- **THEN** all eight classes are pickable on the `starfinder-2e` sheet, Mechanic and Technomancer coming from `sf2e-tech-core`

### Requirement: Ids Unique Across the SF2E Packs

Entry ids MUST be unique across both SF2E packs together, not only within each,
since a server will typically install both for the one sheet. The converter
MUST assign ids from one shared namespace when generating both packs, and
`scripts/build_index.py` MUST fail when two packs with the same `schema_id`
contain the same `_id`.

#### Scenario: Shared feat name

- **WHEN** a future upstream release gives a Player Core feat and a Tech Core feat the same name
- **THEN** the converter gives them different ids, and the build would fail if it did not

### Requirement: Starfinder Rules Text Only

The packs MUST follow SPEC-0002 "Rules Text Only Under Reserved Material"
using a Starfinder denylist. The denylist MUST be drawn from the Reserved
Material notice of the books concerned, with its source recorded in the pack
READMEs. Entries named after reserved material MUST be dropped, as in the PF2E
pack. Against Foundry's data on 2026-12-02 this drops, from Player Core, the
heritages Golarion Survivor Human, Akitonian Ysoki, Akitonian Kasatha and Swarm
Exile Shirren; the Witchwarper paradox Gap Influenced; the Drift feats; the
feats Triune's Chosen, Damoritosh's Claw and Damoritosh's Grip; and the spell
Forge Drift Beacon, to the extent the notice reserves those terms. Each pack
README MUST list the entries it drops.

#### Scenario: Drift feat

- **WHEN** the converter meets the Player Core feat "Drift Strike"
- **THEN** the feat is not written to the pack, and the pack README lists it as omitted

#### Scenario: Setting sentence in a rule

- **WHEN** an ancestry's description names the Pact Worlds in one sentence and states its hit points in another
- **THEN** the pack keeps the hit points and drops the sentence naming the Pact Worlds

### Requirement: One Foundry Converter for Both Systems

`scripts/foundry-pf2e/import_pf2e.py` MUST be generalized to take the Foundry
system (`pf2e` or `sf2e`) and the book as parameters, reading
`packs/<system>/...` from the given checkout. Everything that differs by game
- the skill list, the class tradition map, the reserved-material denylist, the
book, and the output pack directory - MUST be configuration per system and
book, and each setting's denylist MUST be data rather than code inside the
filtering logic. Generating `pf2e-player-core` with the generalized converter
MUST produce byte-identical output to the current converter on the same
upstream checkout. Both packs' READMEs MUST give the sparse-checkout and
converter commands that regenerate them.

#### Scenario: PF2E regression gate

- **WHEN** the generalized converter regenerates `pf2e-player-core` from the same Foundry checkout the current converter is run against
- **THEN** the content files are byte-identical to the current converter's output

#### Scenario: Generating the SF2E packs

- **WHEN** a maintainer runs the converter for system `sf2e` with a sparse checkout of `packs/sf2e/`
- **THEN** it writes both `sf2e-player-core` and `sf2e-tech-core` content files and prints per-type counts for each

### Requirement: Catalogue Registration

The change MUST regenerate and commit `character-sheets/index.json` and
`content-packs/index.json`, and add the sheet and both packs to the tables in
`character-sheets/README.md`, `content-packs/README.md` and the repository
`README.md`. The sheet and both packs MUST pass the `grimoire-contract` CI job.

#### Scenario: Contract job

- **WHEN** the PR adding the sheet and packs runs CI
- **THEN** `validate` and `grimoire-contract` both pass

### Requirement: Error Handling Standards

All error-producing operations MUST follow structured error handling:

- Errors MUST be wrapped with contextual information at each layer boundary (e.g., "failed to create user: database insert failed: connection refused")
- Sentinel errors MUST be defined for domain-specific failure modes that callers need to distinguish programmatically
- Silent error swallowing MUST NOT occur — every error MUST be either returned to the caller, logged with sufficient context, or explicitly handled with a documented reason for suppression
- Structured logging MUST be used for error reporting (key-value pairs, not string interpolation)

#### Scenario: Wrong checkout

- **WHEN** the converter is run for system `sf2e` against a checkout with no `packs/sf2e/` directory
- **THEN** it exits non-zero naming the missing directory, and writes no pack files

#### Scenario: Unknown book

- **WHEN** the converter is asked for a book no Foundry item records
- **THEN** it exits non-zero naming the book, rather than writing empty content files

## Security Requirements

The sheet adds no HTTP surface. Every topic below is governed by
[SPEC-0001](../character-sheet-format/spec.md) "Security Requirements", which
applies to all sheets; this capability does not change that baseline.

### Authentication

Per SPEC-0001 "Security Requirements" § Authentication: no endpoints; the sheet
and packs are static files published through the catalogue indexes and
integrity-checked by digest on install. No deviation.

| Endpoint | Auth | Justification |
|----------|------|---------------|
| (none - static files in `character-sheets/index.json` and `content-packs/index.json`) | Public | The repository is the public add-on registry; files are digest-checked on install |

### Rate Limiting

Per SPEC-0001 § Rate Limiting: not applicable; owned by Grimoire. No deviation.

### Security Headers

Per SPEC-0001 § Security Headers: render containment by the layout and
stylesheet allowlists. No deviation.

### Request Body Size Limits

Per SPEC-0001 § Request Body Size Limits and SPEC-0002 "Content Entries"
(20,000 entries and 32 MiB per content file). No deviation.

### CSRF Protection

Per SPEC-0001 § CSRF Protection: no forms or state-changing endpoints. No
deviation.

### Redirect Validation

Per SPEC-0001 § Redirect Validation: relative or `https:` URLs only. No
deviation.

## Accessibility Requirements

This spec involves user-facing UI. The following are MANDATORY for every UI component this spec produces, per WCAG 2.1 AA:

- **WCAG 2.1 AA compliance** — the minimum conformance target
- **ARIA landmarks** — `role="banner"`, `role="navigation"`, `role="main"`, `role="contentinfo"` on page-structure elements
- **`aria-label` on icon-only controls** — every button or link with no visible text label
- **`aria-live` regions for dynamic content** — `polite` for routine updates, `assertive` for critical status changes (HTMX swaps, auto-refresh panels, real-time status)
- **Keyboard navigation** — logical tab order, Enter/Space activation, Escape to dismiss, arrow keys within composite widgets
- **Focus management in modals and dialogs** — trap focus while open, move focus to the first focusable element on open, return it to the trigger on close

The full checklist behind each line is the SDD plugin's `references/accessibility-requirements.md`; this section is the normative summary and is not expanded inline.
