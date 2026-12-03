---
status: draft
date: 2026-12-03
implements: [ADR-0002]
requires: [SPEC-0003]
---

# SPEC-0006: Starfinder 2E GM Screen Preset

## Graph Edges

- **Implements:** [ADR-0002](../../../adrs/ADR-0002-starfinder-2e-gm-screen-preset.md) — a Starfinder 2E preset whose conditions reference is generated from Foundry's ORC data
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md) — the party panel reads the `starfinder-2e` sheet's fields and computed values, and the generator reuses SPEC-0003's Foundry converter

## Overview

Adds `starfinder-2e`, a GM screen preset for Grimoire's GM screen, as
[ADR-0002](../../../adrs/ADR-0002-starfinder-2e-gm-screen-preset.md) decided.
A GM running a Starfinder 2E campaign applies it from **GM screen → Board →
Community presets** and gets:

- the party's key numbers, read from the `starfinder-2e` character sheet;
- an initiative tracker;
- every condition a Starfinder game uses, in its published ORC wording;
- a scratch note.

The board's layout, party panel, initiative and scratch note are written by
hand. The conditions panels are written by a generator that reads Foundry VTT's
`pf2e` system data at the commit the Starfinder packs were built from, and
reuses the Foundry converter's text cleaning and Reserved Material denylists
(SPEC-0003 "One Foundry Converter for Both Systems", "Starfinder Rules Text
Only"; SPEC-0002 for the pipeline those follow). The preset format is
described in [`gm-screens/README.md`](../../../../gm-screens/README.md).

Out of scope: a starship-combat board, random tables, rules reference beyond
conditions, a Pathfinder 2E preset, and any change to Grimoire or to the
upstream presets.

## Requirements

### Requirement: Preset Identity

The preset MUST be published as `gm-screens/starfinder-2e/starfinder-2e.json`
and MUST validate against `schema/gm-screen.schema.json`, with:

- `format: grimoire://gm-screen/v1`, `id: starfinder-2e`, `version` in semver
  form (`1.0.0` for the first release), `author: jonstump`;
- `name` and `system` both `Starfinder 2e`, matching the `starfinder-2e`
  sheet's own;
- `grimoire_min_version: 1.11.0`, the version that introduced GM screen
  presets;
- a `description` of at most 1,000 characters that names what the board holds:
  the party stats, the initiative tracker, the conditions panels and the
  scratch note;
- `license: ORC` and `license_url: https://paizo.com/orclicense`.

The `id` MUST be `starfinder-2e`, because Grimoire's contract test reads the
party panel's stats against `character-sheets/<preset id>/<preset id>.json`.

#### Scenario: Applying the preset

- **WHEN** a GM of a campaign opens **GM screen → Board → Community presets**
- **THEN** "Starfinder 2e" is listed, and applying it replaces that campaign's board with the preset's panels and changes nothing else

#### Scenario: Contract test finds the sheet

- **WHEN** Grimoire's `test_bundled_gm_screens.py` checks the preset's party stats
- **THEN** it reads `character-sheets/starfinder-2e/starfinder-2e.json` and finds every stat there

### Requirement: Credits

The `attribution` MUST be at most 1,000 characters, the schema's limit. It
MUST contain the ORC Notice, MUST name *Pathfinder Player Core* (© 2023 Paizo
Inc.) and *Starfinder Player Core* (© 2025 Paizo Inc.) as the Licensed
Material, MUST state that Pathfinder, Starfinder and their trademarks are
Paizo Inc.'s Reserved Material and that the preset is not published, endorsed
or specifically approved by Paizo Inc., and MUST credit Foundry VTT's `pf2e`
system as the source of the conditions text.

`gm-screens/starfinder-2e/README.md` MUST carry the full attribution, as each
book's ORC Notice gives it (its designers and authors included), the Foundry
commit the conditions were generated at, the command that regenerates them,
and the conditions left out and why.

#### Scenario: Attribution within the schema limit

- **WHEN** `scripts/build_index.py --check` validates the preset
- **THEN** the attribution passes the 1,000-character limit and names both Player Cores

#### Scenario: Full credits

- **WHEN** a reader opens `gm-screens/starfinder-2e/README.md`
- **THEN** it gives both books' full ORC attribution, the Foundry commit and the regeneration command

### Requirement: Board Layout

The preset MUST hold exactly these five panels, in this order, on Grimoire's
twelve-column grid:

| # | `kind` | `title` | `x` | `y` | `w` | `h` |
|---|--------|---------|-----|-----|-----|-----|
| 1 | `party` | Party | 0 | 0 | 12 | 4 |
| 2 | `initiative` | Initiative | 0 | 4 | 4 | 12 |
| 3 | `reference` | Conditions (first half, generated title) | 4 | 4 | 4 | 12 |
| 4 | `reference` | Conditions (second half, generated title) | 8 | 4 | 4 | 12 |
| 5 | `scratch` | Scratch note | 0 | 16 | 4 | 6 |

Every panel MUST satisfy `x + w ≤ 12`, and no two panels may overlap. The
preset MUST NOT contain `table`, `counter`, `clocks`, `pools` or `note`
panels. Starfinder 2E has no table-wide resource counter, and random tables are
left for a later version (ADR-0002).

#### Scenario: Loads as laid out

- **WHEN** Grimoire's contract test loads the preset as a board
- **THEN** all five panels load with the positions above, and none is moved or dropped

### Requirement: Party Panel

The `party` panel MUST have `include_inactive: false` and exactly these
eleven `stats`, in this order:

| `label` | `value` | `max` | `style` |
|---------|---------|-------|---------|
| HP | `hp_current` | `hp_max` | `number` |
| Temp HP | `hp_temp` | `null` | `number` |
| AC | `armor_class` | `null` | `number` |
| Perception | `perception` | `null` | `number` |
| Fortitude | `fortitude` | `null` | `number` |
| Reflex | `reflex` | `null` | `number` |
| Will | `will` | `null` | `number` |
| Class DC | `class_dc` | `null` | `number` |
| Hero Points | `hero_points` | `3` | `pips` |
| Dying | `dying` | `4` | `pips` |
| Wounded | `wounded` | `null` | `number` |

Every `value`, and every `max` that is a name, MUST be a field or computed
value of `character-sheets/starfinder-2e/starfinder-2e.json`. A numeric `max`
MUST equal the `max` of that field on the sheet.

#### Scenario: A renamed sheet field

- **WHEN** a change renames the sheet's `hp_temp` field without updating the preset
- **THEN** Grimoire's contract test fails in the `grimoire-contract` CI job, naming the stat

#### Scenario: Dying shown against its limit

- **WHEN** a character's `dying` value is 2
- **THEN** the party panel shows two of four pips filled

### Requirement: Initiative and Scratch Panels

The `initiative` panel MUST have `mode: ordered` and `resets: scene`, because
Starfinder 2E creatures act in order of their initiative rolls. The `scratch`
panel MUST carry no `config` or `state`.

#### Scenario: Ending a scene

- **WHEN** the GM presses **End scene**
- **THEN** the initiative tracker clears, and the party, conditions and scratch panels are unchanged

### Requirement: Conditions From Foundry's ORC Data

The conditions panels MUST hold one section for each condition item in
Foundry's `pf2e` system data at the pinned commit that is either:

- in `packs/sf2e/conditions/`, with `system.publication.title` *Starfinder
  Player Core* and `system.publication.license` `ORC`; or
- in `packs/pf2e/conditions/`, with `system.publication.title` *Pathfinder
  Player Core* and `system.publication.license` `ORC`.

Items from any other book MUST be left out, even when ORC. At commit
`6b1bc5fd06080261a9ace4ab31307a9173a65f33` this keeps 45 conditions: the 42
of *Pathfinder Player Core*, plus Glitching, Suppressed and Untethered, and
leaves out Cursebound (*Pathfinder Player Core 2*). Where the two directories
hold a condition with the same name, the Starfinder item MUST be used.

Both the `sf2e` and the `pf2e` Reserved Material denylists in
`scripts/foundry-pf2e/reserved/` MUST be applied, as SPEC-0003 "Starfinder
Rules Text Only" applies them to the packs: a condition whose name matches
either MUST be left out, and a sentence, list item or table row in a
condition's text that matches either MUST be dropped.

#### Scenario: Starfinder's own conditions

- **WHEN** the generator runs at the pinned commit
- **THEN** the conditions panels include Glitching, Suppressed and Untethered with their Starfinder Player Core text

#### Scenario: A condition from another book

- **WHEN** a condition item records *Pathfinder Player Core 2* as its book, as Cursebound does
- **THEN** no section is written for it, and the README lists it as left out

#### Scenario: A condition not marked ORC

- **WHEN** a condition item from *Pathfinder Player Core* has a `license` other than `ORC`
- **THEN** no section is written for it

### Requirement: Condition Text

Each condition's section MUST have the condition's name as its `title` and
its rules text as its `text`. The text MUST be produced from
`system.description.value` by the Foundry converter's own `text()` cleaning,
which turns Foundry's HTML and inline macros into plain paragraphs, lists and
`|`-separated table rows. The text MUST contain no HTML tag.

Before cleaning, every `@Localize[key]` in a description MUST be replaced by
the value of `key` from Foundry's `static/lang/sf2e-overrides-en.json` when
that file has it, and from `static/lang/en.json` otherwise. Starfinder's own
wording is used wherever Foundry gives one.

Each section's text MUST be no longer than 8,000 characters. A condition whose
cleaned text is empty, or longer than 8,000 characters, MUST stop the
generator with an error naming it. It MUST NOT be written empty or cut short.

#### Scenario: Sickened in Starfinder's wording

- **WHEN** the generator reads Sickened, whose description is `@Localize[PF2E.condition.sickened.rules]`
- **THEN** its section holds the text from `sf2e-overrides-en.json`, which names serums, not elixirs and potions

#### Scenario: A link to another item

- **WHEN** a condition's description links another condition with `@UUID[Compendium.pf2e.conditionitems.Item.Off-Guard]`
- **THEN** the section's text reads "Off-Guard", with no macro left in it

#### Scenario: Missing localisation

- **WHEN** a description's `@Localize` key is in neither language file
- **THEN** the generator exits non-zero naming the condition and the key, and writes nothing

### Requirement: Two Alphabetical Conditions Panels

The conditions MUST be sorted by name and split into two `reference` panels:
the first takes the first half, rounded up, and the second takes the rest.
Each panel's `title` MUST be `Conditions X–Y`, where X and Y are the first
letters of its first and last condition's names, joined by an en dash. At the
pinned commit this gives "Conditions B–H" (23 sections, Blinded to Hostile)
and "Conditions I–W" (22 sections, Immobilized to Wounded).

Neither panel may hold more than 30 sections or more than 60,000 characters of
section text. If more conditions than two panels can hold are ever selected,
the generator MUST stop with an error rather than drop any.

#### Scenario: Split at the pinned commit

- **WHEN** the generator runs against commit `6b1bc5fd06080261a9ace4ab31307a9173a65f33`
- **THEN** panel 3 is "Conditions B–H" with 23 sections and panel 4 is "Conditions I–W" with 22, each in alphabetical order

#### Scenario: Too many conditions

- **WHEN** a later commit adds conditions so that 61 are selected
- **THEN** the generator exits non-zero saying two panels hold at most 60, and writes nothing

### Requirement: Generator

The conditions panels MUST be written by `scripts/foundry-pf2e/gm_screen.py`.
It takes the path to a checkout of `foundryvtt/pf2e` as its argument, and it
MUST import `text()` and `reserved()` from `import_pf2e.py` rather than copy
them. The pack converter's command line and output MUST NOT change.

The generator MUST:

- read the preset already in `gm-screens/starfinder-2e/starfinder-2e.json` and
  rewrite only the two `reference` panels whose titles begin with
  `Conditions`: their `title` and `config.sections`, keeping their position and
  size;
- leave every other panel and every top-level field exactly as it found them;
- stop with an error, writing nothing, when the preset does not hold exactly
  two such panels;
- write the JSON with two-space indentation, keys in the order it found them,
  non-ASCII characters as themselves and a trailing newline, so that a run with
  nothing changed in Foundry leaves the file byte-for-byte the same;
- print how many conditions each panel holds and which conditions it left out,
  with the reason.

The sparse checkout it needs (`packs/pf2e/conditions`, `packs/sf2e/conditions`,
`static/lang/en.json` and `static/lang/sf2e-overrides-en.json`) MUST be
given in the script's docstring and in the preset README, with the pinned
commit.

#### Scenario: Hand-written panels survive a run

- **WHEN** the party panel's stats have been edited by hand and the generator runs
- **THEN** the party panel is unchanged and only the two conditions panels are rewritten

#### Scenario: Regeneration is stable

- **WHEN** the generator runs twice at the pinned commit
- **THEN** the second run leaves `starfinder-2e.json` byte-for-byte identical

#### Scenario: Pack converter unchanged

- **WHEN** `import_pf2e.py --system sf2e` runs after this change
- **THEN** it accepts the same arguments and writes the same packs as before

### Requirement: Catalogue

The change MUST regenerate and commit `gm-screens/index.json` with
`scripts/build_index.py`. The root `README.md` GM screen preset table MUST
gain a "Starfinder 2e" row linking `gm-screens/starfinder-2e/` and naming what
the board holds, in the style of the existing rows.

#### Scenario: Index is current

- **WHEN** CI runs `scripts/build_index.py --check`
- **THEN** it validates the preset and finds it in `gm-screens/index.json` with a matching digest

### Requirement: Tests

`scripts/tests/test_starfinder_gm_screen.py` MUST check the committed preset:

- the five panels, positions and party stats this spec lists;
- 45 condition sections across the two panels, sorted by name and split as
  "Two Alphabetical Conditions Panels" says;
- Glitching, Suppressed and Untethered present and Cursebound absent;
- no section longer than 8,000 characters, no panel over 30 sections or
  60,000 characters, and no HTML tag or `@` macro left in any text.

It MUST also run the generator against a small hand-built Foundry tree under
`scripts/tests/fixtures/` and check that it:

- keeps only *Starfinder Player Core* and *Pathfinder Player Core* ORC items;
- prefers `sf2e-overrides-en.json` for `@Localize`;
- rewrites only the conditions panels;
- is byte-for-byte stable across two runs.

The fixture MUST hold invented condition text, never Foundry's own. The tests
run in the `validate` job's existing pytest step. This change MUST NOT add a
CI job, step or workflow.

Before the PR, the preset MUST be applied to a Starfinder campaign in Grimoire
and its party, initiative and conditions panels read.

#### Scenario: A condition panel over the limit

- **WHEN** a hand edit puts 31 sections in one conditions panel
- **THEN** the test fails, naming the panel

#### Scenario: Generator touches a hand-written panel

- **WHEN** a change to the generator makes it rewrite the scratch panel
- **THEN** the fixture test fails

### Requirement: Error Handling Standards

The generator MUST follow SPEC-0002 "Error Handling Standards", as the Foundry
converter does (SPEC-0003). A missing checkout directory, an unreadable or
malformed Foundry or preset file, a missing localisation key, an empty or
over-long condition, too many conditions, or a preset without exactly two
conditions panels MUST stop it with a non-zero exit and one line naming the
problem and the file or condition concerned, before it writes the preset. No
error may be ignored. An item that is skipped on purpose (another book, not
ORC, a reserved name) is reported in the run's output, not silently dropped.

#### Scenario: Wrong checkout

- **WHEN** the generator is run against a checkout without `packs/sf2e/conditions/`
- **THEN** it exits non-zero naming the missing directory, and the preset file is unchanged

#### Scenario: Malformed condition file

- **WHEN** one condition's JSON file fails to parse
- **THEN** the generator exits non-zero naming that file, and the preset file is unchanged
