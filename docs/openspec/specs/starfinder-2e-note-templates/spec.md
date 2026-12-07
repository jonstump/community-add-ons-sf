---
status: draft
date: 2026-12-06
implements: [ADR-0003]
---

# SPEC-0007: Starfinder 2E Note Templates

## Graph Edges

- **Implements:** [ADR-0003](../../../adrs/ADR-0003-starfinder-2e-note-templates.md): hand-written Starfinder 2E note templates in `templates/starfinder-2e/`
- **Related:** [SPEC-0005](../starfinder-2e-starship/spec.md), whose starship fields the Starship Scene template names its fields after

## Overview

Adds eight Grimoire note templates for Starfinder 2E, as [ADR-0003](../../../adrs/ADR-0003-starfinder-2e-note-templates.md) decided. A GM downloads them from the template browser into a campaign and creates wiki pages from them:

| Template | Category | Priority |
| --- | --- | --- |
| Starship Scene | Encounters | 1 |
| Victory Point Subsystem | Encounters | 1 |
| Encounter | Encounters | 1 |
| Hazard | Encounters | 1 |
| Star System / Planet | Locations | 2 |
| Station / Starport | Locations | 2 |
| Item | Items | 2 |
| Creature / NPC | Characters | 2 |

A template is a manifest and a markdown body. It fetches nothing and runs nothing. The format is described in [`docs/note-templates.md`](../../../note-templates.md) and validated by `schema/note-template.schema.json`.

Out of scope:
- Pathfinder 2E templates;
- any generator, or any text, DC table or statblock taken from a book or from Foundry's data;
- placeholder substitution, which Grimoire's template format does not have;
- any change to Grimoire, to the template schema, to CI, or to the generic, D&D 5e and Draw Steel templates.

## Requirements

### Requirement: Folder and Identity

Every template MUST live at `templates/starfinder-2e/<id>/`, holding `<id>.yml` and `<id>.md`. The folder MUST hold a `_folder.yml` with `name: Starfinder 2e`.

Each manifest MUST validate against `schema/note-template.schema.json`, with:

- `id` equal to its directory name, prefixed `sf2e-`;
- `kind: note-template`;
- `version` in semver form (`1.0.0` for the first release);
- `system: Starfinder 2e`, the value the `starfinder-2e` sheet and preset use;
- `category` one of the existing categories (**Characters**, **Items**, **Encounters**, **Locations**);
- a one-line `description`;
- `author: jonstump`;
- `grimoire_min_version` the same value the repository's other templates use.

The ids MUST be:

| Template | Id |
| --- | --- |
| Starship Scene | `sf2e-starship-scene` |
| Victory Point Subsystem | `sf2e-victory-point-subsystem` |
| Encounter | `sf2e-encounter` |
| Hazard | `sf2e-hazard` |
| Star System / Planet | `sf2e-star-system` |
| Station / Starport | `sf2e-station` |
| Item | `sf2e-item` |
| Creature / NPC | `sf2e-creature` |

#### Scenario: Manifest validates

- **WHEN** the index check runs over `templates/`
- **THEN** every Starfinder manifest passes the schema, and its `id` matches its directory

#### Scenario: Folder is named in the browser

- **WHEN** a GM opens the template browser
- **THEN** the Starfinder templates are grouped under "Starfinder 2e", by category

### Requirement: Page Body

Each body MUST be markdown with frontmatter that sets:

- `title`, a plain noun matching the template's name (`Starship Scene`, not a placeholder);
- `icon`, a Grimoire campaign icon name;
- `visibility: gm`.

Each body MUST:

- be structure only: headings, tables, bold field labels and bare list items, with blank cells and fields left blank;
- end with the line `*Source: [[book:BOOK-ID:PAGE]]*`;
- not use placeholder syntax such as `{{name}}`, since Grimoire does not substitute it.

A body MAY carry one short worked example of a table row where the repository's other templates do, provided the example is invented and not taken from a book.

#### Scenario: A page is created

- **WHEN** a GM creates a page from a Starfinder template
- **THEN** the page has the template's title and icon, is visible to the GM only, and shows its headings and empty fields for the GM to fill in

#### Scenario: Source line

- **WHEN** a GM reads the end of any Starfinder template body
- **THEN** it ends with `*Source: [[book:BOOK-ID:PAGE]]*`

### Requirement: No Rules Text

A body MUST NOT contain:

- rules text, a statblock, a DC table, a threat or XP table, or an item or hazard entry copied or paraphrased from a published book or from Foundry's data;
- the Reserved Material that SPEC-0003 "Starfinder Rules Text Only" excludes.

Field and heading names MAY use the game's own terms (Perception, Stealth DC, Disable, Reset, Victory Points, Threat), because the format guide allows structure and field names.

#### Scenario: Review finds no book text

- **WHEN** the repository owner reads each body against the books before the PR
- **THEN** every table holds headings only, or invented example rows, and no sentence of rules text appears

### Requirement: Template Contents

Each body MUST carry the headings below, in this order, as a minimum. A body MAY add headings after the listed ones.

**Starship Scene** (Encounters):
- Objective and how the scene ends (victory, defeat, escape);
- Scene type;
- Player ship, with fields named after the `starfinder-2e-starship` sheet;
- Enemy ships, as a table (name, level, role, notes);
- Positions and facing;
- Crew roles, as a table (role, who, notes);
- Phases or rounds, as a table the GM fills in;
- Hazards and terrain;
- Complications;
- Rewards.

**Victory Point Subsystem** (Encounters):
- Subsystem type (influence, chase, research, infiltration, other);
- Objective;
- Victory Points needed, and the failure threshold;
- Time pressure;
- Skills and DCs, as a table (skill, DC, effect, notes);
- Complications, as a table;
- Outcomes by Victory Points, as a table;
- Rewards.

**Encounter** (Encounters):
- Party level and size;
- Threat rating and budget;
- Objective;
- Setting and terrain;
- Creatures, as a table (name, level, role, count);
- Hazards;
- Tactics;
- Scaling for a larger or smaller party;
- Rewards.

**Hazard** (Encounters):
- Level, complexity and traits;
- Stealth DC;
- Description;
- Disable, as a table (skill, DC, effect);
- AC, saves and Hit Points;
- Reset;
- Routine;
- Effects by degree of success;
- Notes.

**Star System / Planet** (Locations):
- Star and position in the system;
- Bodies, as a table;
- Gravity and atmosphere;
- Climate and biomes;
- Inhabitants;
- Points of interest;
- Travel;
- Encounters;
- Hooks and secrets.

**Station / Starport** (Locations):
- Operator, location and size;
- Services, as a table;
- Security and docking;
- Notable NPCs, as a table;
- Factions;
- Rumours;
- Hooks and secrets.

**Item** (Items):
- Level, price and Bulk;
- Traits;
- Usage;
- Activation;
- Effect;
- Upgrades or augmentation slots;
- Notes.

**Creature / NPC** (Characters):
- Level, traits and role;
- Perception, languages and skills;
- Defenses (AC, saves, Hit Points);
- Speeds;
- Attacks;
- Abilities and actions, laid out for the three-action economy;
- Motivation (wants, fears, secret);
- Hooks.

The repository owner MUST check the field names against the Starfinder books before the PR, since nothing else does.

#### Scenario: Starship Scene fields

- **WHEN** a GM creates a page from Starship Scene
- **THEN** it has an objective, a player-ship block, an enemy-ship table, a crew-roles table and a phases table, each empty

#### Scenario: Starship fields agree with the sheet

- **WHEN** a reader compares the Starship Scene's player-ship block with the `starfinder-2e-starship` sheet
- **THEN** a field the sheet has uses the same name in the template

### Requirement: Catalogue

`templates/README.md` MUST list each template in its "Available templates" table, with link, system, category and description. `templates/index.json` MUST list each template and MUST be generated by CI, never edited by hand.

#### Scenario: Catalogue is complete

- **WHEN** the index is regenerated
- **THEN** it lists all eight templates and the "Starfinder 2e" folder, and the regenerated file matches the committed one

### Requirement: Scope

The change MUST NOT alter the generic, D&D 5e or Draw Steel templates, the schema, the index generator, CI or Grimoire. It MUST add no Pathfinder 2E template.

#### Scenario: Diff stays in scope

- **WHEN** the PR's diff is read
- **THEN** it touches only `templates/starfinder-2e/`, `templates/README.md`, `templates/index.json` and these design documents

## Testing

Tests are manual: the index check validates manifests, and the owner reviews the bodies.
