---
status: proposed
date: 2026-12-19
decision-makers: [jonstump]
extends: [ADR-0005, ADR-0006]
related: [ADR-0001, ADR-0007]
governs: [SPEC-0016]
---

# ADR-0009: A character creator and rules checker in the PF2E and SF2E sheets, fed by structured data the Foundry converter carries

## Context and Problem Statement

The `pathfinder-2e` and `starfinder-2e` sheets pick ancestries, heritages,
backgrounds, classes, features, feats and spells from the ORC packs, and
`on_pick` grants a background's skills and feat and a class's features. That is
as far as they go. A player still builds a character by hand: they work out
ability boosts on paper, remember which levels give which feats, and add hit
points at each level. Two validators check the whole sheet: heritage against
ancestry, and no modifier above +4 at 1st level.

Grimoire 1.12.0 can do much more. Its install-time validator
(`backend/services/characters/schema.py`) accepts `prompts` (paged windows of
`choose`, `distribute`, `entry`, `entries`, `number` and `select` steps whose
`apply` writes, picks and grants), a `start_prompt`, and `actions` (buttons
such as Rest). It also accepts up to 200 `validators` and 1,500 `computed`
values built from `ref`, `count_each`, `sum_each`, `sum_where`, `has_ref` and
`at`. No community sheet uses prompts yet.

A checker also needs data the packs don't carry as data yet. Feat prerequisites
are free text (`"Adapted Cantrip; can cast 3rd rank spells"`). A class lists
only its 1st-level features. A spell's traditions are one comma-separated
string. Items have text bulk (`"L"`) and no AC, category or weapon traits.
Foundry's pf2e data does hold most of this: `classFeatLevels`,
`skillIncreaseLevels`, the class `items` map with each feature's level,
`acBonus`, `dexCap`, armor and weapon `category`, weapon `group` and `traits`,
numeric `bulk`, and SF2E's `grade`.

How should the two sheets guide creation and level-up and check the rules, and
where should the structured data they read come from?

## Decision Drivers

* **One format, two systems.** PF2E and SF2E share the sheet format and the
  converter (ADR-0005, ADR-0006). What is built once must mirror to the other
  with only system-specific changes (SF2E's extra skills and item grade).
* **The formula language is closed.** It has no object type, no list literals
  and no text splitting. `default_from` reads fields only. A computed name
  can't also be a field name, and an unknown name is refused at install. Any
  structured data has to be shaped so formulas can read it.
* **Properties must be declared.** A pack property that the sheet's
  `content_types` doesn't declare is dropped when the pack loads (and
  `build_index.py` now refuses it, #125). A sheet's declaration wins over a
  pack's own.
* **Packs are regenerated, never hand-edited** (SPEC-0002). Anything added to a
  pack must come out of `scripts/foundry-pf2e/import_pf2e.py` again on the next
  run, with ids unchanged.
* **The checker warns; it does not block.** Grimoire shows validator messages.
  Homebrew, archetypes and GM rulings break any rule, so validators default to
  `warning` and only plain arithmetic errors are `error`.
* **Upstream scope.** `CLAUDE.md` says "the upstream `pathfinder-2e` sheet
  itself is not changed". This work changes it. That change has to be recorded
  and kept apart for the upstream PR.

## Considered Options

* **A. The converter carries the structured properties; the sheets gain
  prompts, actions, validators and computed values.**
* **B. A separate post-process script enriches the generated packs; the
  sheets are as in A.**
* **C. Sheets only: prompts and validators over the existing free-text data,
  with no pack changes.**

## Decision Outcome

Chosen option: **A**. The converter carries the new properties, because every
one of them is either in Foundry's data or worked out from data the converter
already reads. A second pass over the generated JSON would have to re-read
Foundry to find the same values, and it would have to be kept in step with the
converter's ids. The sheets then gain the creator and the checker.

**The sheets (both, mirrored):**

1. **Creation.** `level` defaults to `0`, which means "not yet created", and
   `start_prompt: {prompt: "create", when: "level == 0"}` opens a paged
   `create` prompt. Its pages are ancestry and heritage, then background,
   class, ability boosts, skills, starting feats, and spells for a
   spellcaster. Catalog steps are `entry`/`entries`; ability boosts are a
   `distribute` over the six abilities. `apply` picks the entries (so their
   `on_pick` grants run), writes the modifiers and sets `level` to 1. Pages a
   player skips are kept with `later` prompts.
2. **Level-up.** A `level_up` prompt opens from an action. It covers hit
   points (`number`, with `average` from `hp_per_level` plus Constitution),
   ability boosts at 5/10/15/20, skill increases, feat picks gated on the class
   progression, and spells up to the new maximum rank. Its `apply` grants that
   level's class features from the progression.
3. **Actions.** These are Rest (HP from Constitution × level, spell slots and
   focus points back, `wounded` cleared, `doomed` down by 1), Refocus, Hero
   Point and the like. The full set is in SPEC-0016.
4. **Derived fields.** `default_from` on HP, saves, key ability,
   proficiencies, speed, size and languages reads the picked entries. These are
   fields, since `default_from` can't read computed values.
5. **Checker.** It adds validators and `computed` helpers. The boosts must add
   up; no feat may be above the character's level or miss its structured
   prerequisites; no spell may be above the maximum rank or off the tradition;
   armor and weapons must match the class's proficiencies; trained skills must
   cover the class and background; bulk must stay under the limit; invested
   items must be 10 or fewer; and the key ability and tradition must match the
   class. The two existing validators stay.

**The packs (converter-carried, declared in both sheets in the same change):**

| Type | New properties |
|---|---|
| feat | `prereq_level` (number), `prereq_abilities` (list: `ability`, `min`), `prereq_skills` (list: `skill`, `rank`), `prereq_feats` (list: `id`) |
| class | `progression` (list, one row per level 1-20: `level`, `feature_ids`, `feature_names`, `class_feat`, `skill_feat`, `general_feat`, `ancestry_feat`, `skill_increase`, `ability_boosts`, `max_rank`), `caster` (`full`/`bounded`/`none`), `key_options` (multiselect) |
| spell | `tradition_list` (multiselect), `kind` (`cantrip`/`spell`/`focus`) |
| item (new sheet type) | the 9 existing pack fields, plus `bulk_value`, `item_type`, `ac_bonus`, `dex_cap`, `check_penalty`, `speed_penalty`, `strength_req`, `armor_category`, `armor_group`, `weapon_category`, `weapon_group`, `damage`, `weapon_traits`, `invested_trait`, and SF2E `grade` |

`prereq_abilities` is the `{ability: min}` map the request asked for. It is
stored as a two-column `list`, because content-type properties have no object
type. A formula reads it as
`count_each(row.prereq_abilities, row.min > <ability modifier>)`. Prerequisite
text the converter can't parse stays in `prerequisites`, and no structured
property is guessed from it.

### Consequences

* Good, because a new character is guided from an empty sheet to a legal
  1st-level build, and the same data guides every level after it.
* Good, because the checker reads data, not prose. A pack regeneration that
  changes a prerequisite changes the check with it.
* Good, because one converter run still makes every pack. There is no second
  script to forget.
* Neutral, because `level` now starts at 0. A character saved without ever
  touching level will see the creator once. Setting the level by hand or
  putting the prompt aside clears it.
* Bad, because the `pathfinder-2e` sheet changes, against the line in
  `CLAUDE.md`. The upstream PR for this work has to go separately from the
  content-pack PRs, and `CLAUDE.md`'s fork-scope note is updated to say so.
* Bad, because prompts need Grimoire 1.12.0 or later, and older Grimoire
  refuses the sheet at install. Both sheets' READMEs must say so.
* Bad, because structured prerequisites cover only what the parser recognises
  (attribute minimums, skill ranks, feat names, levels). Other conditions,
  such as "claw unarmed attack" or "worships a deity", are left to the
  companion assistant described in SPEC-0016.

### Confirmation

* Grimoire's `validate_schema` accepts both sheets. A test runs it from
  `scripts/tests` when a Grimoire checkout is present, and skips otherwise.
* Formula tests in `scripts/tests` evaluate the validators against fixture
  characters: a legal build passes, and each broken rule fires its message.
* `python3 scripts/build_index.py --check`, the sheet layout checks and the
  pack checks pass. Every changed sheet and pack bumps its `version`.
* `/sdd:check` finds `Governing: ADR-0009, SPEC-0016` comments in the converter
  and tests.

## Pros and Cons of the Options

### A. The converter carries the structured properties

* Good, because the Foundry fields (`classFeatLevels`, `items[].level`,
  `acBonus`, `dexCap`, `bulk.value`, `traits`, `grade`) are read where the rest
  of the entry is built, under the same ids.
* Good, because SPEC-0002's "regenerate, don't hand-edit" rule holds without a
  new step.
* Neutral, because the converter grows by a prerequisite parser and a caster
  table. Both are small, and both are tested with fixtures.
* Bad, because a change to the converter rewrites every pack it builds. The
  regression gate has to allow the new properties.

### B. Post-process enrichment script

* Good, because the converter stays as it is.
* Bad, because the script must re-read Foundry to find values the converter
  already had, and match entries by id after the fact.
* Bad, because there are two scripts to run in order, and a pack rebuilt with
  only the first silently loses its checker data.

### C. Sheets only, over the free text

* Good, because no pack changes, and no pack version bumps.
* Bad, because formulas can't parse prose. Prerequisite, progression and bulk
  checks would be impossible or wrong (`"L"` is not a number), and level-up
  could not grant features by level.
* Bad, because spell-tradition checks would rely on substring matches in a
  comma-separated string.

## Architecture Diagram

```mermaid
flowchart LR
    F[Foundry pf2e / sf2e data<br/>classes, feats, spells, equipment] --> C[import_pf2e.py<br/>+ prereq parser<br/>+ progression and caster table<br/>+ item properties]
    C --> P[(ORC packs<br/>pf2e-player-core, -2, gm-core<br/>sf2e-player-core, tech-core, gm-core,<br/>alien-core, galactic-ancestries)]
    P -->|declared in content_types| S[pathfinder-2e / starfinder-2e sheets]
    S --> SP[start_prompt: create<br/>level == 0]
    S --> LU[level_up prompt<br/>via action]
    S --> A[actions: Rest, Refocus, ...]
    S --> V[validators + computed<br/>checker]
    V -. rules formulas can't express .-> AS[companion assistant<br/>Grimoire MCP, optional]
```

## More Information

* Governs SPEC-0016 (character creator and rules checker). That spec requires
  SPEC-0001 (sheet format) and SPEC-0002 (content packs).
* Extends ADR-0005 and ADR-0006. The packs stay one per ORC book, and the same
  converter builds them all.
* ADR-0007 put `item` in pack-declared types only. This ADR moves `item` into
  the two sheets' `content_types`, so a character can pick gear. The packs keep
  their own declaration, and the sheet's wins when both exist.
* The prompt, action and step contract is read from Grimoire 1.12.0's
  `schema.py` (`_validate_prompts`, `_validate_write_steps`,
  `_validate_actions`), since `docs/character-sheets.md` doesn't document it
  yet. SPEC-0016 adds that documentation.
* ADR-0008 (Grimoire characters into Foundry actors) is uncommitted in the main
  checkout and unrelated. This ADR takes the next number after it.
