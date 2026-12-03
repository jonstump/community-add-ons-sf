---
status: implemented
date: 2026-12-03
implements: [ADR-0001]
requires: [SPEC-0003]
---

# SPEC-0005: Hephaistos 2E Character Importer

## Graph Edges

- **Implements:** [ADR-0001](../../../adrs/ADR-0001-hephaistos-2e-character-importer.md) — a YAML importer for Hephaistos 2E's Pathbuilder-format export
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md) — every field the importer fills is a field of the `starfinder-2e` sheet

## Overview

Adds `hephaistos-2e`, a character importer add-on that reads a character
exported from [Hephaistos 2E](https://sf2e.hephaistos.online/) and builds it on
the `starfinder-2e` sheet. Hephaistos 2E's JSON export is in Pathbuilder 2e's
format (`{"success": true, "build": {...}}`) with Starfinder's skills
`computers` and `piloting` added to `build.proficiencies`, as
[ADR-0001](../../../adrs/ADR-0001-hephaistos-2e-character-importer.md) records.

The importer is YAML only and reads uploaded files only. It imports the
player's choices (identity, ability modifiers, proficiency ranks, feats,
spells, strikes and gear) and leaves every value the sheet works out to the
sheet. The importer format is described in
[`docs/character-importers.md`](../../../character-importers.md).

Out of scope: importing by link, a script-backed importer, changes to the
upstream `pathbuilder-2e` importer, and starships (Hephaistos 2E exports
characters only).

## Requirements

### Requirement: Importer Identity

The importer MUST be published as `importers/hephaistos-2e/hephaistos-2e.yml`
with:

- `id: hephaistos-2e`, `kind: character-importer`, `version` in semver form,
  `name: Hephaistos 2E`, and `author: jonstump`;
- `grimoire_min_version` no lower than the version that introduced YAML
  character importers (`1.9.0`);
- `homepage: https://sf2e.hephaistos.online` and an `attribution` that credits
  Hephaistos 2E as the tool the file comes from;
- `importer.sheet: starfinder-2e`.

The manifest MUST NOT have a `url` block, a `script` block or an `extensions`
list. Hephaistos needs sign-in and has no public link to fetch, and its export
is plain `.json`, so the file is recognised by its contents alone.

The `description` MUST say how to get the file out of Hephaistos 2E, that it
builds the character on the `starfinder-2e` sheet, and that when Grimoire
offers both "Hephaistos 2E" and "Pathbuilder 2e" for the file, the player picks
"Hephaistos 2E".

#### Scenario: Any player can install it

- **WHEN** a player without admin rights opens **Characters → Import a character** and installs `hephaistos-2e` for their own account
- **THEN** Grimoire accepts it, because it reads uploaded files only and runs no script

#### Scenario: Index entry

- **WHEN** `python3 scripts/build_index.py --check` runs
- **THEN** it validates the manifest and finds `hephaistos-2e` listed in the root `index.json` with the other add-ons

### Requirement: Recognising a Hephaistos Export

`importer.detect` MUST hold exactly these two paths:

- `$.build.abilities`
- `$.build[?(@.computers >= 0 && @.piloting >= 0)]`

The second path selects the `proficiencies` object only when it has both
Starfinder skills, with any rank, so an untrained character (both 0) is still
recognised and a Pathfinder 2e export from Pathbuilder is not.

#### Scenario: Hephaistos export

- **WHEN** a player uploads a Hephaistos 2E export whose `build.proficiencies` has `computers` and `piloting`
- **THEN** `hephaistos-2e` detects it

#### Scenario: Untrained in both Starfinder skills

- **WHEN** the export has `"computers": 0` and `"piloting": 0`
- **THEN** `hephaistos-2e` still detects it

#### Scenario: Pathfinder export

- **WHEN** a player uploads a Pathbuilder 2e export of a Pathfinder character, which has no `computers` or `piloting`
- **THEN** `hephaistos-2e` does not detect it, and only `pathbuilder-2e` is offered

#### Scenario: Both importers match

- **WHEN** a player uploads a Hephaistos 2E export with both importers installed
- **THEN** Grimoire offers both, because `pathbuilder-2e`'s `detect` also matches, and the importers README and both descriptions tell the player to pick "Hephaistos 2E"

### Requirement: Identity and Ability Fields

The importer MUST map:

| Sheet field | From |
| --- | --- |
| `hero_name`, and the character's `name` | `$.build.name` |
| `level` | `$.build.level` |
| `xp` | `$.build.xp` |
| `ancestry`, `heritage`, `background` | `$.build.ancestry`, `$.build.heritage`, `$.build.background` |
| `klass` | `$.build.class` |
| `deity` | `$.build.deity`, with `"Not set"` read as empty |
| `size` | `$.build.sizeName` |
| `strength` … `charisma` | `$.build.abilities.str` … `cha`, with `transform: modifier` |
| `key_ability` | `$.build.keyability`, mapping `str`→`strength` … `cha`→`charisma` |

The ability fields MUST be read from the six scores, not from
`abilities.breakdown`, because the sheet stores modifiers and the boosts by
source are already summed in the scores.

#### Scenario: Ability score to modifier

- **WHEN** the export has `"con": 18`
- **THEN** the sheet's `constitution` is `4`

#### Scenario: Key ability

- **WHEN** the export has `"keyability": "con"`
- **THEN** the sheet's `key_ability` is `constitution`

### Requirement: Proficiency Ranks and Skills

The importer MUST map the ranks Hephaistos records, because training chosen at
later levels cannot be worked out by the sheet:

- `perception_prof`, `fortitude_prof`, `reflex_prof`, `will_prof` and
  `class_dc_prof` from `$.build.proficiencies.perception`, `.fortitude`,
  `.reflex`, `.will` and `.classDC`;
- `skills_trained`, `skills_expert`, `skills_master` and `skills_legendary`
  from the keys of `$.build.proficiencies` whose rank is 2, 4, 6 and 8, with
  `keys: true` and `transform: titlecase`;
- `lore_1_name`/`lore_1_prof` and `lore_2_name`/`lore_2_prof` from
  `$.build.lores[0]` and `$.build.lores[1]`.

The skill lists MUST include Computers and Piloting when the character is
trained in them. No extra mapping is needed: the rank filters read every key in
`proficiencies`, and only names that are options of the sheet's skill fields
are kept.

#### Scenario: Starfinder skill at expert

- **WHEN** the export has `"piloting": 4`
- **THEN** the sheet's `skills_expert` includes `Piloting`

#### Scenario: Saves and weapon groups are not skills

- **WHEN** `proficiencies` also holds `fortitude`, `martial` and `heavy` at rank 4 or 2
- **THEN** none of them appears in a skill list on the sheet

### Requirement: Feats, Spells and Languages

The importer MUST map:

- `feats` from the name (`[0]`) of each entry in `$.build.feats` whose type
  (`[2]`) is not `Heritage`, because the heritage has its own field;
- `spells` from `$.build.spellCasters[*].spells[*].list[*]`,
  `$.build.focus..focusCantrips[*]` and `$.build.focus..focusSpells[*]`;
- `spell_tradition` from `$.build.spellCasters[0].magicTradition` (title case),
  `spell_prof` from `$.build.spellCasters[0].proficiency`, and `focus_max` from
  `$.build.focusPoints`;
- `languages` from `$.build.languages`, joined with `", "`.

Feats of every other type Hephaistos records (ancestry, class, general, skill
and awarded feats) MUST be imported.

#### Scenario: Awarded feat

- **WHEN** the export lists a feat whose type is `Awarded Feat`
- **THEN** it is in the sheet's `feats`

#### Scenario: Non-caster

- **WHEN** `spellCasters` is empty
- **THEN** no spell, tradition or spell proficiency is imported, and the import still succeeds

### Requirement: Strikes and Equipment

The importer MUST map `strikes` from `$.build.weapons[*]` with these columns:

- `name` from `@.display`;
- `bonus` from `@.attack`, with `transform: signed`;
- `damage` from the template `{@.die} {@.damageType}`.

A weapon's `grade` MUST NOT be imported, because the sheet's strikes have no
column for it. The strike columns Starfinder adds (`range`, `ammo`,
`capacity`, `expend`, `traits`) have no source in the export and MUST be left
for the player.

The importer MUST map `equipment` from `$.build.armor[*]` (`name` from
`@.display`, `qty` from `@.qty`) and from `$.build.equipment[*]` (`name` from
`@[0]`, `qty` from `@[1]`).

#### Scenario: Strike

- **WHEN** the export has a weapon with `"display": "Fist"`, `"attack": 12`, `"die": "1d4"` and `"damageType": "B"`
- **THEN** the sheet has a strike named `Fist` with bonus `+12` and damage `1d4 B`

### Requirement: Credits

The importer MUST NOT map `$.build.money.cp`, `.sp`, `.gp` or `.pp` to coin
fields: the `starfinder-2e` sheet has none, and Grimoire's validator fails an
importer that names a field the sheet lacks.

`credits` SHOULD be mapped from the place Hephaistos 2E records a character's
credits. Until an export holding credits confirms that place, `credits` MUST
be left for the player rather than mapped from a guessed key.

#### Scenario: Credits not yet confirmed

- **WHEN** the importer is published before an export with credits has been read
- **THEN** the manifest has no `credits` mapping, and the importer's comment says why

### Requirement: Values Left to the Sheet

The importer MUST NOT map a value the `starfinder-2e` sheet works out, so the
sheet keeps computing it after import:

- hit points (`hp_max`), from `attributes` or anywhere else;
- AC and its parts (`ac_prof`, `ac_item_bonus`, `ac_dex_cap`), including
  `acTotal`;
- `speed`;
- weapon and armour proficiencies (`weapon_proficiencies`,
  `armor_proficiencies`);
- class features (`features`; the export's `specials`), which the sheet's class
  pick grants.

#### Scenario: Derived hit points

- **WHEN** a level-5 Soldier with Constitution +4 is imported
- **THEN** `hp_max` is not set by the importer, and the sheet computes it from the ancestry, class, Constitution and level

### Requirement: Catalogue

The importer MUST have a row in the table in [`importers/README.md`](../../../../importers/README.md)
saying it reads Hephaistos 2E's JSON export and builds on
[`starfinder-2e`](../../../../character-sheets/starfinder-2e/), and the
README MUST say to pick "Hephaistos 2E" when Grimoire offers both it and
"Pathbuilder 2e". The repository's root `README.md` MUST also list it in its
"Character importers" table, beside `pathbuilder-2e`.

#### Scenario: Player reads the catalogue

- **WHEN** a player looks for a way to import a Hephaistos character
- **THEN** the importers README names `hephaistos-2e`, the sheet it builds on, and which importer to pick when both are offered

### Requirement: Tests

The importer MUST be covered by Grimoire's `test_bundled_importers.py` in this
repository's `grimoire-contract` CI job, which loads every importer through
Grimoire's validator and fails on a path that does not compile or a field the
sheet lacks.

A test in `scripts/tests/` MUST check the importer against a hand-built
fixture with the shape of a Hephaistos 2E export, using Grimoire's own
importer engine:

- `detect` accepts the fixture, and accepts it with `computers` and `piloting`
  both 0;
- `detect` rejects the fixture with `computers` and `piloting` removed;
- the mapped fields match the values the fixture was built with.

The test MUST skip, saying why, when Grimoire's backend cannot be imported, so
the `validate` job (which has no Grimoire checkout) still passes. The
`grimoire-contract` job SHOULD run it with Grimoire's backend available.

The fixture MUST be written by hand. A real player's export MUST NOT be
committed.

#### Scenario: Grimoire not available

- **WHEN** `python3 -m pytest scripts/tests` runs without a Grimoire checkout
- **THEN** the importer test is reported as skipped, not failed

#### Scenario: Grimoire available

- **WHEN** the `grimoire-contract` job runs the test with Grimoire's backend on the path
- **THEN** the detect and mapping checks run against Grimoire's engine

## Error Handling

The importer is declarative YAML with no code of its own. Grimoire reports a
file no importer detects, and a value a field cannot take, through its import
dialog. A key missing from an export imports nothing for that field rather than
failing the import. SPEC-0002 "Error Handling Standards" does not apply: it
covers command-line scripts, and this importer has none.

## Accessibility

The importer adds no layout, stylesheet or control. Everything a player sees
while importing is Grimoire's import dialog, so SPEC-0001 "Accessibility
Requirements" has nothing for it to meet.
