---
status: draft
date: 2026-12-19
implements: [ADR-0009]
requires: [SPEC-0001, SPEC-0002]
---

# SPEC-0016: PF2E and SF2E Character Creator and Rules Checker

## Graph Edges

- **Implements:** [ADR-0009](../../../adrs/ADR-0009-character-creator-and-rules-checker-for-pf2e-and-sf2e.md) — the sheets gain a creator, a level-up flow, table actions and a checker, and the converter carries the structured data they read
- **Requires:** [SPEC-0001](../character-sheet-format/spec.md) — the sheet format the prompts, actions, validators and computed values are written in
- **Requires:** [SPEC-0002](../content-packs/spec.md) — the content packs and generator pipeline the new pack properties come out of

## Overview

This spec adds a character creator, a level-up flow, at-table actions and a
rules checker to the `pathfinder-2e` and `starfinder-2e` sheets, per ADR-0009.
It also enriches the ORC packs those sheets pick from with the structured data
the checker reads. The packs are `pf2e-player-core`, `pf2e-player-core-2`,
`pf2e-gm-core`, `sf2e-player-core`, `sf2e-tech-core`, `sf2e-gm-core`,
`sf2e-alien-core` and `sf2e-galactic-ancestries`.

Everything here uses only what Grimoire 1.12.0 already accepts: `start_prompt`,
`prompts`, `actions`, `on_pick`, `default_from`, `validators` and `computed`.
The contract was read from Grimoire's install-time validator,
`backend/services/characters/schema.py`. The `starfinder-2e-starship` sheet
has no content types and is not changed.

The work lands in this order: the format support and the sheets first (which
declare every new property), then the converter and the regenerated packs.

Terms: an **ability** is one of the six attribute modifiers the sheets store
(`strength` to `charisma`, as modifiers, not scores). The **progression row**
for a level is `at(ref(klass, 'progression'), L - 1)`.

## Requirements

### Requirement: Format Support for Prompts and Actions

`schema/character-sheet.schema.json` MUST accept the top-level keys
`start_prompt`, `prompts` and `actions`, and the field key `on_change`, in the
shapes Grimoire 1.12.0's validator accepts. `docs/character-sheets.md` MUST
document them in a new "Prompts and actions" section: step types, the `apply`
verbs, `later` pages, the `answer`/`row`/`entry` names, and the limits (30
prompts, 20 steps a prompt, 30 actions, 50 steps an action). Both sheets MUST
set `grimoire_min_version` to `1.12.0` or later.

#### Scenario: Sheet with prompts passes the contract check

- **WHEN** `python3 scripts/build_index.py --check` validates a sheet that declares `start_prompt`, `prompts` and `actions`
- **THEN** the JSON schema accepts it and the index check passes

#### Scenario: Unknown prompt key refused

- **WHEN** a sheet's prompt step carries a key the schema does not list
- **THEN** the JSON schema check fails, naming the key

### Requirement: Creation Start Prompt

Each sheet MUST treat `level == 0` as "not yet created". `level` MUST
accept 0 (`min: 0`, `default: 0`). The sheet MUST declare
`start_prompt: {"prompt": "create", "when": "level == 0"}`. The `create`
prompt MUST be `paged`, with its pages in this order:

1. ancestry, then heritage
2. background
3. class, then key ability
4. ability boosts
5. skills
6. starting feats
7. spells, for a spellcaster only

Catalog picks MUST be `entry` or `entries` steps. The heritage step's
`filter` MUST offer only the picked ancestry's heritages and versatile
heritages. The `apply` MUST:

- `pick` the ancestry, heritage, background and class, so each one's
  `on_pick` runs;
- `set` the six abilities and `key_ability`;
- `pick` the starting feats and spells;
- `set` `level` to 1.

A page a player skips SHOULD name a `later` prompt that asks that page's
question again.

#### Scenario: New character opens the creator

- **WHEN** a player opens a new `pathfinder-2e` character whose `level` is 0
- **THEN** Grimoire opens the `create` prompt on its ancestry page

#### Scenario: Creation completes

- **WHEN** the player confirms the `create` prompt with a Dwarf, an Ancestral-Linguistics heritage, the Acolyte background and the Cleric class
- **THEN** `ancestry`, `heritage`, `background` and `klass` hold those entries, their `on_pick` grants have run, and `level` is 1

#### Scenario: Heritage list narrowed

- **WHEN** the player has picked Elf on the ancestry page
- **THEN** the heritage step offers Elf heritages and versatile heritages only

#### Scenario: Existing character untouched

- **WHEN** a character whose `level` is 3 is opened
- **THEN** the `create` prompt does not open

### Requirement: Creation Ability Boosts

The boosts page MUST size its steps from the picked entries' structured
properties:

- **Ancestry.** The ancestry's `boost_list` adds +1 to each ability it names,
  `free_boosts` free boosts go to abilities not in `boost_list`, and
  `flaw_list` subtracts 1. A `select` step MUST offer the alternative of two
  free boosts and no flaw. The sheet records that choice in an
  `ancestry_boost_mode` field.
- **Background.** One boost from `boost_choices`, plus `free_boosts` free
  boosts to other abilities.
- **Class.** +1 to the chosen key ability.
- **Free.** Four free boosts as a `distribute` step over the six abilities
  with the pattern `"1,1,1,1"`.

Within one source no ability may take two boosts. Each free-boost step MUST be
a `distribute` (or `select`) whose `options` formula leaves out the abilities
that source has already boosted. The `apply` MUST set each ability to the sum
of its boosts minus its flaws.

#### Scenario: Standard dwarf boosts

- **WHEN** the player picks Dwarf (`boost_list` constitution and wisdom, `free_boosts` 1, `flaw_list` charisma), takes the standard mode, puts the ancestry free boost into strength, takes wisdom from the Acolyte's `boost_choices` and a free boost to strength, makes wisdom the Cleric key, and puts the four free boosts on strength, constitution, wisdom and intelligence
- **THEN** the abilities are strength +3, dexterity 0, constitution +2, intelligence +1, wisdom +4, charisma -1

#### Scenario: Alternative ancestry boosts

- **WHEN** the player takes "two free boosts, no flaw" for a Dwarf
- **THEN** the ancestry step offers two free boosts over all six abilities, charisma takes no flaw, and `ancestry_boost_mode` is `free`

#### Scenario: Same ability twice from one source refused

- **WHEN** the player tries to put both background boosts on wisdom
- **THEN** the background free-boost step does not offer the ability already chosen from `boost_choices`

### Requirement: Creation Skills, Feats and Spells

The skills page MUST let the class's `on_pick` `choose` rules ask for the
class's skills, and MUST add a `choose` step targeting `skills_trained` with
`count` equal to the Intelligence modifier the boosts page produced (0 hides
it). The feats page MUST offer:

- one ancestry feat: `category` Ancestry, `level` 1, traits naming the
  ancestry or heritage;
- one class feat when the class's level-1 progression row has `class_feat`:
  `category` Class, `level` 1, traits naming the class.

The background's feat arrives by its existing `on_pick` grant. The spells
page MUST be visible only when the class's `caster` is not `none`. It MUST
offer cantrips (`kind` cantrip) and 1st-rank spells (`kind` spell, `rank` 1)
whose `tradition_list` contains the tradition, and a `select` of tradition
when the class's `tradition` is empty. The `apply` MUST set
`spell_tradition`.

#### Scenario: Wizard spells

- **WHEN** the player picks Wizard
- **THEN** the spells page offers arcane cantrips and arcane 1st-rank spells only

#### Scenario: Fighter skips spells

- **WHEN** the player picks Fighter
- **THEN** the spells page is hidden and no spells are picked

#### Scenario: Witch chooses a tradition

- **WHEN** the player picks a class whose `tradition` is empty and whose `caster` is `full`
- **THEN** a tradition `select` appears, and the spell steps filter on the answer

### Requirement: Level-Up Prompt

Each sheet MUST declare a `level_up` prompt and a "Level up" action that
opens it. The prompt MUST be offered for levels 1 to 19. It MUST be paged
with these steps:

- **Hit points.** A `number` step with `default` and `average` both
  `ref(klass, 'hp_per_level') + constitution`, `min` 1. Its answer is added
  to `hp_current`. `hp_max` follows its `default_from`.
- **Ability boosts.** A `distribute` of pattern `"1,1,1,1"`, visible only
  when the new level's progression row has `ability_boosts`.
- **Skill increase.** A `select` of one skill, visible only when the row has
  `skill_increase`. It adds the skill to the next proficiency tier.
- **Feats.** One `entry` step each for class, skill, general and ancestry
  feats. Each is visible only when the row has that flag, and each filters on
  `entry.level <= level + 1` and the feat's category.
- **Spells.** An `entries` step, visible when the class's `caster` is not
  `none`, offering spells of the tradition up to the new row's `max_rank`.

The `apply` MUST set `level` to `level + 1`, `pick` the chosen feats and
spells, and `grant` the new row's `feature_ids`/`feature_names` into
`features`, with `carry` `origin` set to the class name and `source`
`klass`.

#### Scenario: Level 1 to 2 fighter

- **WHEN** a level-1 Fighter with constitution +2 confirms `level_up`
- **THEN** the HP step offers 12, `level` becomes 2, a class feat and a skill feat are picked, and the level-2 features are granted

#### Scenario: Level 4 to 5 boosts

- **WHEN** a level-4 character levels up
- **THEN** the ability-boost step is shown with four boosts to distribute

#### Scenario: No boosts at level 3

- **WHEN** a level-2 character levels up
- **THEN** the ability-boost step is hidden

### Requirement: Partial Boosts

A boost to an ability already at +4 or higher MUST raise it by 1 only when
that ability already holds a partial boost; otherwise it MUST mark a partial
boost. Each sheet MUST keep one checkbox field per ability,
`<ability>_partial`, and the level-up `apply` MUST update both the ability
and its partial flag.

#### Scenario: First partial boost

- **WHEN** strength is +4, `strength_partial` is false, and the level-5 boosts include strength
- **THEN** strength stays +4 and `strength_partial` becomes true

#### Scenario: Second partial boost

- **WHEN** strength is +4, `strength_partial` is true, and the level-10 boosts include strength
- **THEN** strength becomes +5 and `strength_partial` becomes false

### Requirement: Rest and Table Actions

Each sheet MUST declare these actions:

| Action | Writes |
|---|---|
| `rest` (Rest for the night) | `hp_current` += `max(1, constitution) * level`, capped at `hp_max`; every `slots_N_used` to 0; `focus_used` to 0; `doomed` down by 1, floored at 0; `wounded` to 0 when the rest brings HP to `hp_max` |
| `refocus` | `focus_used` down by 1, floored at 0 |
| `hero_point_gain` / `hero_point_spend` | `hero_points` up by 1, capped at 3 / down by 1, floored at 0 |
| `recover` (Recover from dying) | `dying` to 0, `wounded` up by 1, with a `confirm` |
| `treat_wounds` | opens a prompt whose `number` answer heals `hp_current`, capped at `hp_max` |
| `level_up` | opens `level_up` |

The layouts (desktop and mobile) MUST show each action with `<g-action>`.

#### Scenario: Rest restores

- **WHEN** a level-3 character with constitution +1, `hp_current` 10, `hp_max` 30, two 1st-rank slots used, `focus_used` 1 and `doomed` 1 presses Rest
- **THEN** `hp_current` is 13, `slots_1_used` is 0, `focus_used` is 0 and `doomed` is 0

#### Scenario: Rest with negative constitution

- **WHEN** a level-2 character with constitution -1 presses Rest
- **THEN** `hp_current` rises by 2

#### Scenario: Recover asks first

- **WHEN** the player presses Recover from dying
- **THEN** Grimoire asks for confirmation before setting `dying` to 0 and raising `wounded`

### Requirement: Derived Fields From Picks

`default_from` MUST derive these fields from the picked entries, as fields,
never as computed values:

- `hp_max`
- `fortitude_prof`, `reflex_prof`, `will_prof` and `perception_prof`
- `key_ability`, from the class's first `key_options`
- `ac_prof`
- `weapon_proficiencies` and `armor_proficiencies`
- `speed`, `size`, `senses` and `languages`
- `spell_tradition` and the spell-slot totals

A `default_from` formula MUST NOT name a computed value.

#### Scenario: Picking a class fills saves

- **WHEN** a player picks Wizard on a sheet with no saves set by hand
- **THEN** `will_prof` reads 4 and `fortitude_prof` reads 2

#### Scenario: Computed name refused

- **WHEN** a `default_from` names `armor_class`
- **THEN** Grimoire's validator refuses the sheet at install

### Requirement: Checker Ability-Boost Accounting

The sheet MUST compute `ability_total` (the sum of the six abilities) and
`ability_total_expected`, where:

```
ability_total_expected =
    len(boost_list) + free_boosts − len(flaw_list)   (ancestry, standard mode)
  + 2                                                (ancestry, free mode, instead of the line above)
  + 1 + background free_boosts                       (background)
  + 1                                                (class key)
  + 4                                                (free)
  + 4 × number of boost levels at or below `level`, less partial boosts
```

Validators (severity `warning`) MUST fire when:

- `ability_total` differs from `ability_total_expected` at level 1-4, with
  an ancestry and a background picked;
- in standard mode, an ability in the ancestry's `boost_list` is below +1 at
  level 1;
- the key ability is below +1;
- in standard mode at level 1, an ability in `flaw_list` is above +3 (a
  flawed ability can reach at most +3 at creation).

#### Scenario: Legal level-1 spread

- **WHEN** the Standard-dwarf-boosts scenario's character is checked
- **THEN** no boost-accounting warning fires

#### Scenario: One boost too many

- **WHEN** the same character's dexterity is edited from 0 to +1
- **THEN** the warning "Your ability modifiers add up to 10, but your ancestry, background, class and free boosts give 9." fires

#### Scenario: Flaw not placed

- **WHEN** a standard-mode dwarf at level 1 has charisma +4
- **THEN** the flaw warning fires

### Requirement: Checker Feat Gating and Prerequisites

The checker MUST warn when:

- any picked feat's `level` is above the character's `level`;
- any picked feat's `prereq_level` is above `level`;
- any row of a feat's `prereq_abilities` names an ability whose modifier is
  below `min`;
- any row of a feat's `prereq_skills` names a skill whose rank (trained 1,
  expert 2, master 3, legendary 4) is below `rank`;
- any row of a feat's `prereq_feats` names an id `has_ref(feats, id)` does
  not find;
- the number of class, ancestry, skill or general feats is more than the
  progression rows at or below `level` allow (the skill count allows one more,
  for the background's feat).

Each message MUST name what is wrong, and MAY count how many feats break the
rule. Freeform feats have no structured prerequisites and MUST NOT trigger the
prerequisite rules.

#### Scenario: Feat above level

- **WHEN** a level-2 character holds a 4th-level feat
- **THEN** the warning "A feat is above your level." fires

#### Scenario: Missing prerequisite feat

- **WHEN** a character holds Adaptive Adept, whose `prereq_feats` lists `adapted-cantrip`, without Adapted Cantrip
- **THEN** the prerequisite-feat warning fires

#### Scenario: Attribute minimum unmet

- **WHEN** a feat's `prereq_abilities` holds `{ability: strength, min: 2}` and strength is +1
- **THEN** the attribute-prerequisite warning fires

### Requirement: Checker Spell Gating and Tradition

The sheet MUST compute `max_spell_rank`. It is the current progression row's
`max_rank` when the class has a progression, or else
`caster_level > 0 ? min(10, ceil(level / 2)) : 0`. The checker MUST warn
when:

- a picked spell's `rank` is above `max_spell_rank`;
- a picked spell or cantrip with a non-empty `tradition_list` does not list
  `spell_tradition`, for a character with `is_caster`;
- `spell_tradition` differs from a class's non-empty `tradition`.

Focus spells (`kind` focus) MUST be exempt from the tradition rule.

#### Scenario: Rank too high

- **WHEN** a level-3 wizard holds a 3rd-rank spell
- **THEN** the warning "A spell is above the highest rank you can cast." fires

#### Scenario: Off-tradition spell

- **WHEN** a cleric (divine) holds an arcane-only spell
- **THEN** the tradition warning fires

### Requirement: Checker Proficiencies Match the Class

The checker MUST warn when:

- `armor_category` (or any equipped `gear` item's `armor_category`) is one
  in which the class's rank is 0;
- an equipped `gear` weapon's `weapon_category` (simple, martial, advanced)
  is one in which the class's matching `*_weapons` rank is 0;
- a skill in the class's `trained_skills` or the background's `skills` is
  missing from `skills_trained`;
- `skills_master` is not empty below level 7, or `skills_legendary` is not
  empty below level 15.

#### Scenario: Wizard in heavy armor

- **WHEN** a wizard's `armor_category` is `heavy`
- **THEN** the warning "You are not trained in heavy armor." fires

#### Scenario: Background skill dropped

- **WHEN** an Acolyte's `skills_trained` lacks Religion
- **THEN** the trained-skills warning fires

### Requirement: Checker Bulk and Investment

The sheet MUST add a `gear` `content_list` of the `item` type. Its per-entry
fields are `qty` (number, default 1), `equipped` (checkbox) and `invested`
(checkbox). The sheet MUST compute:

- `bulk_carried` as
  `floor(sum_qty(equipment, 'bulk') + sum_qty(gear, 'bulk_value'))`;
- `bulk_limit` as `5 + strength` (encumbered past it);
- `bulk_max` as `10 + strength`;
- `invested_count` across both lists.

The checker MUST warn when `bulk_carried > bulk_limit` (encumbered), MUST
raise an `error` when `bulk_carried > bulk_max`, and MUST warn when
`invested_count > 10`.

#### Scenario: Over the maximum

- **WHEN** a strength +1 character carries 12 Bulk
- **THEN** the error "You carry more than your maximum Bulk." fires

#### Scenario: Eleven invested items

- **WHEN** eleven items are marked invested
- **THEN** the warning "You can invest no more than 10 items." fires

### Requirement: Checker Key Ability

The checker MUST warn when `key_ability` is not in the class's
`key_options`.

#### Scenario: Fighter with intelligence key

- **WHEN** a Fighter's `key_ability` is `intelligence`
- **THEN** the key-ability warning fires

### Requirement: Existing Validators Kept

The heritage-matches-ancestry and 1st-level +4 validators MUST be kept, with
their messages unchanged. All new validators MUST default to `warning`; only
the Bulk-maximum rule MAY be `error`. Every validator MUST pass on a sheet
where nothing is picked, at `level` 0.

#### Scenario: Empty sheet is clean

- **WHEN** a new character is created and the creator is put aside
- **THEN** no validator fires

### Requirement: Pack Enrichment for Creation Data

The converter MUST emit, from Foundry's data:

- **ancestry:** `boost_list` (multiselect of lowercase ability names),
  `free_boosts` (number) and `flaw_list` (multiselect);
- **background:** `boost_choices` (multiselect) and `free_boosts` (number);
- **class:** `key_options` (multiselect of lowercase ability names);
  `simple_weapons`, `martial_weapons`, `advanced_weapons` and
  `unarmed_attacks` (proficiency numbers 0/2/4/6/8, as the armor fields); and
  `caster` (`full`, `bounded` or `none`, from a table in the converter's
  config).

The existing text properties (`boosts`, `flaws`, `key_ability`) MUST stay.

#### Scenario: Dwarf boost data

- **WHEN** the converter builds Dwarf
- **THEN** `boost_list` is `["constitution", "wisdom"]`, `free_boosts` is 1 and `flaw_list` is `["charisma"]`

#### Scenario: Champion is not a full caster

- **WHEN** the converter builds Champion
- **THEN** `caster` is `none`, even though Foundry's `spellcasting` is 1

### Requirement: Pack Enrichment for Feat Prerequisites

The converter MUST parse each feat's prerequisite text into:

- `prereq_level` (number: the feat's `level`, or a larger level the text
  names);
- `prereq_abilities` (a list with `ability` and `min` columns), from
  "Strength +2" and the like;
- `prereq_skills` (a list with `skill` and `rank` columns), from "trained in
  Athletics" and the like;
- `prereq_feats` (a list with an `id` column), from a clause that names a
  feat in the same build.

A clause the parser does not recognise MUST stay only in `prerequisites`.
The parser MUST NOT guess.

#### Scenario: Skill prerequisite parsed

- **WHEN** a feat's prerequisite is "expert in Athletics"
- **THEN** `prereq_skills` is `[{skill: "Athletics", rank: 2}]`

#### Scenario: Unparsed clause kept as text

- **WHEN** a feat's prerequisite is "claw unarmed attack"
- **THEN** all structured prerequisite lists are empty and `prerequisites` still reads "claw unarmed attack"

### Requirement: Pack Enrichment for Class Progressions

Each class MUST carry `progression`, a list of 20 rows. Each row has these
columns:

- `level`
- `feature_ids` and `feature_names`: that level's features, from Foundry's
  class `items` map
- `class_feat`, `skill_feat`, `general_feat`, `ancestry_feat` and
  `skill_increase`: flags from `classFeatLevels`, `skillFeatLevels`,
  `generalFeatLevels`, `ancestryFeatLevels` and `skillIncreaseLevels`
- `ability_boosts`: true at levels 5, 10, 15 and 20
- `max_rank`: `min(10, ceil(level / 2))` for a full caster,
  `min(9, ceil(level / 2))` for a bounded caster, and 0 otherwise

The existing level-1 `feature_ids`/`feature_names` MUST stay.

#### Scenario: Wizard level 2 row

- **WHEN** the converter builds Wizard
- **THEN** row 2 has `class_feat` and `skill_feat` true, `ancestry_feat` false and `max_rank` 1

### Requirement: Pack Enrichment for Spell Lists

Each spell MUST carry `tradition_list` (a multiselect of Arcane, Divine,
Occult and Primal) and `kind` (`cantrip`, `spell` or `focus`, from Foundry's
traits). The comma-separated `traditions` text MUST stay for display.

#### Scenario: Focus spell

- **WHEN** the converter builds a spell with the `focus` trait
- **THEN** `kind` is `focus`

### Requirement: Pack Enrichment for Item Properties

Each sheet MUST declare an `item` content type with the nine fields the packs'
`item` already has, plus:

- `bulk_value` (number; L is 0.1, negligible is 0)
- `item_type` (armor, weapon, shield, consumable, equipment or the like)
- `ac_bonus`, `dex_cap`, `check_penalty`, `speed_penalty` and
  `strength_req` (numbers)
- `armor_category` and `armor_group`
- `weapon_category`, `weapon_group` and `damage`
- `weapon_traits` (text)
- `invested_trait` (checkbox)
- `grade` (SF2E only)

The converter MUST emit these from Foundry's `acBonus`, `dexCap`,
`checkPenalty`, `speedPenalty`, `strength`, `category`, `group`, `damage`,
`traits`, `bulk.value` and `grade`. The pack-declared `item` types in
`_meta.json` MUST gain the same fields, so that the Compendium view and the
sheet agree.

#### Scenario: Full plate

- **WHEN** the converter builds Full Plate
- **THEN** `ac_bonus` is 6, `dex_cap` is 0, `armor_category` is `heavy` and `bulk_value` is 4

#### Scenario: SF2E grade

- **WHEN** the converter builds an SF2E weapon whose Foundry `grade` is `ultimate`
- **THEN** its `grade` reads `ultimate`

### Requirement: Declared, Versioned and Indexed Together

Every property a pack emits MUST be declared in the matching sheet's
`content_types` in the same change, or before it (`build_index.py` refuses
undeclared properties). Every changed sheet and pack MUST bump its `version`,
and `python3 scripts/build_index.py` MUST be re-run so the index is current.

#### Scenario: Undeclared property

- **WHEN** a pack emits `prereq_skills` that the sheet does not declare
- **THEN** `build_index.py --check` fails

### Requirement: One Build, Two Systems

The PF2E sheet MUST be built first, and the SF2E sheet MUST mirror it. The SF2E
sheet keeps its own skill list (with Computers and Piloting), its `credits`,
and the `grade` item property. Formulas that list skills MUST be generated
for each system's skill list, not copied by hand.

#### Scenario: SF2E skills in the checker

- **WHEN** a Soldier's class `trained_skills` includes Piloting and `skills_trained` lacks it
- **THEN** the SF2E trained-skills warning fires

### Requirement: Install-Time Validation

Each sheet MUST pass Grimoire 1.12.0's `validate_schema`. A test in
`scripts/tests` MUST run it when a Grimoire checkout is found (via
`GRIMOIRE_SRC`, or `../grimoire-sf` beside the repository), and skip
otherwise. Formula tests MUST evaluate every new validator against fixture
characters, one legal and one breaking each rule.

#### Scenario: Grimoire not present

- **WHEN** CI runs without a Grimoire checkout
- **THEN** the install-time test is skipped, and the JSON schema and formula tests still run

### Requirement: Companion Assistant Workflow

A companion assistant MAY be added as a skill. It would read a character
through Grimoire's API or MCP (`get_character`), run the sheet's validators,
and explain in prose the rules the formulas can't express: unparsed
prerequisites, archetype dedications, deity and anathema, and proficiency
increases from class features. It MUST NOT write to the character without the
player's confirmation. This spec does not require it to be built.

#### Scenario: Explaining an unparsed prerequisite

- **WHEN** the assistant reads a character holding Accursed Claws without a claw attack
- **THEN** it reports the prerequisite "claw unarmed attack" as unchecked by the sheet and asks the player to confirm

### Requirement: Upstream Separation

The `pathfinder-2e` sheet change MUST go upstream as its own PR, apart from
the content-pack PRs, and `CLAUDE.md`'s fork-scope note MUST record that this
work changes the upstream sheet. `Governing:` comments MUST be kept on the
fork and stripped on the upstream branch.

#### Scenario: Upstream branch

- **WHEN** the upstream PR branch is prepared
- **THEN** it holds the sheet, schema and docs changes and no `docs/adrs`, `docs/openspec` or `Governing:` comments

### Requirement: Error Handling Standards

The converter's new code MUST follow the existing `fail()` convention:

- A missing Foundry field the spec requires MUST stop the build with a
  message naming the entry and the field.
- A class missing from the `caster` table MUST stop the build.
- An unparsed prerequisite clause MUST NOT be an error. It is counted, and
  the count is printed in the run summary.

#### Scenario: New class without a caster entry

- **WHEN** Foundry adds a class the `caster` table does not list
- **THEN** the converter exits non-zero, naming the class
