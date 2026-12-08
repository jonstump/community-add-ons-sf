---
status: draft
date: 2026-12-07
implements: [ADR-0004]
requires: [SPEC-0001]
---

# SPEC-0008: Forged in the Dark Character Sheet and SRD Abilities Pack

## Graph Edges

- **Implements:** [ADR-0004](../../../adrs/ADR-0004-add-forged-in-the-dark-and-dungeon-world-systems.md) — the Blades SRD sheet goes first, and the later Forged in the Dark sheets copy it
- **Requires:** [SPEC-0001](../character-sheet-format/spec.md) — `forged-in-the-dark` is a character sheet in that format

## Overview

This spec adds a character sheet for the **Forged in the Dark engine**, taken
from the Blades in the Dark System Reference Document (SRD). One Seven Design
publishes the SRD under CC BY 3.0 Unported. It also adds a content pack of the
SRD's generic special abilities. ADR-0004 makes this sheet the base that
`wicked-ones` and `valiant-ones` copy their structure from.

The SRD is narrower than the core book. It contains:

- the engine: 12 actions under 3 attributes, stress and trauma, harm and
  armor, load, coin and stash, vices, and xp;
- a **generic** playbook template;
- about 40 generic special abilities.

It does **not** contain the seven playbooks (Cutter, Hound, Leech, Lurk,
Slide, Spider, Whisper), their abilities, items or xp triggers, heritages, or
the Duskwall setting. The sheet therefore records any playbook, and the
player types in what their book gives them.

Not covered here:

- The crew sheet. It is shared by the group, so a later spec makes it a
  separate sheet, as the starship sheet sits beside `starfinder-2e`.
- An importer.
- Content from the core book outside the SRD.

## Requirements

### Requirement: Sheet Identity and Naming

The sheet MUST be published as
`character-sheets/forged-in-the-dark/forged-in-the-dark.json` with:

- `"id": "forged-in-the-dark"`;
- `"system": "Forged in the Dark"`;
- an initial `version` of `1.0.0`;
- `"license": "CC-BY-3.0"`;
- `license_url` `https://creativecommons.org/licenses/by/3.0/`.

The sheet's name and `system` MUST NOT contain "Blades in the Dark", because
the licence forbids that name in a product title. The sheet's description MAY
say that it is based on the Blades in the Dark SRD.

The sheet MUST ship `forged-in-the-dark.html`, `forged-in-the-dark.css`,
`forged-in-the-dark.mobile.html` and `forged-in-the-dark.mobile.css`, plus a
`README.md`.

The sheet MUST NOT reproduce the following:

- One Seven Design artwork;
- the Blades in the Dark logo or the One Seven Design logo;
- the printed playbooks' trade dress (their fonts, textures and page frame).

It MAY use the Forged in the Dark logo only together with the trademark notice
in "Licence Attribution".

#### Scenario: Sheet published

- **WHEN** `python3 scripts/build_index.py` runs after the sheet is added
- **THEN** `character-sheets/index.json` lists `forged-in-the-dark` with digests for its JSON, layout and stylesheet files, and the build reports no errors

#### Scenario: Title with the Blades name

- **WHEN** a reviewer finds "Blades in the Dark" in the sheet's `name` or `system`
- **THEN** the change does not meet this spec

### Requirement: Licence Attribution

The sheet and the pack MUST each set `attribution` to One Seven Design's
required text, word for word, exactly as given on
<https://bladesinthedark.com/node/33>:

> This work is based on Blades in the Dark (found at http://www.bladesinthedark.com/), product of One Seven Design, developed and authored by John Harper, and licensed for our use under the Creative Commons Attribution 3.0 Unported license (http://creativecommons.org/licenses/by/3.0/).

If either one shows the Forged in the Dark logo, its attribution MUST also
carry the trademark notice: "Blades in the Dark™ is a trademark of One Seven
Design. The Forged in the Dark Logo is © One Seven Design, and is used with
permission."

The sheet's README MUST record:

- the URL the wording was copied from;
- the date it was copied;
- the SRD exclusions: the Duskwall setting, NPCs, artwork, maps and the rest
  of the core book.

Neither the sheet nor the pack MAY imply that One Seven Design endorses it.

#### Scenario: Paraphrased credit

- **WHEN** the `attribution` differs from the licensing page's text by any word
- **THEN** the change does not meet this spec

### Requirement: Actions and Attributes

The sheet MUST carry the twelve SRD actions as `number` fields from 0 to 4,
grouped under three attributes:

| Attribute | Actions |
|---|---|
| Insight | Hunt, Study, Survey, Tinker |
| Prowess | Finesse, Prowl, Skirmish, Wreck |
| Resolve | Attune, Command, Consort, Sway |

Each attribute's rating MUST be a computed value equal to the number of its
actions that have at least one dot. In the formula language that is the sum
of `min(action, 1)` over its four actions. Both layouts MUST draw each action
as four `<g-pips>`.

#### Scenario: Attribute rating

- **WHEN** a character has Hunt 2, Study 0, Survey 1 and Tinker 0
- **THEN** the sheet shows Insight 2

#### Scenario: Action above 4

- **WHEN** a player enters 5 for Skirmish
- **THEN** the value is refused as out of range

### Requirement: Stress, Trauma and Vice

The sheet MUST hold the following:

- **Stress:** a `number` from 0 to 9, drawn as nine pips.
- **Trauma:** a `multiselect` with exactly the SRD's eight trauma conditions:
  Cold, Haunted, Obsessed, Paranoid, Reckless, Soft, Unstable and Vicious.
- **Vice:** a `select` with the SRD's seven vice types (Faith, Gambling,
  Luxury, Obligation, Pleasure, Stupor and Weird), and a text field for the
  vice purveyor.

A validator MUST warn when four trauma conditions are marked, because the
SRD retires the character at that point. Per SPEC-0001 "Validators Warn
Only", the character MUST still save.

#### Scenario: Fourth trauma

- **WHEN** a player marks a fourth trauma condition
- **THEN** the sheet warns that the character must retire, and the character still saves

### Requirement: Harm, Healing and Armor

The sheet MUST hold harm as text fields in three levels:

| Level | Boxes | Penalty shown beside it |
|---|---|---|
| 3 | one | "Need Help" |
| 2 | two | "-1D" |
| 1 | two | "Reduced Effect" |

It MUST also hold:

- a healing clock as a `number` from 0 to 4, drawn as four pips;
- three armor checkboxes: armor, heavy and special.

#### Scenario: Recording harm

- **WHEN** a character takes "Broken Leg" as level-2 harm
- **THEN** the player enters it in one of the two level-2 boxes, and both layouts show it with the -1D penalty

### Requirement: Load and Items

The sheet MUST hold the following:

- **Planned load:** a `select` with the options Light, Normal and Heavy.
- **Items:** a `list` with columns for name, load and a "carried" checkbox.
- **Load carried:** a computed value totalling the load of the carried items.
- **Load limit:** a computed value from the SRD:
  - Light 3, Normal 5, Heavy 6;
  - Light 5, Normal 7, Heavy 8 when the character has the Mule ability
    (`has_ref(abilities, …)` on the Mule entry, or a freeform entry named
    Mule).

A validator MUST warn when the load carried exceeds the load limit. The SRD
gives no standard item list, so the item list starts empty for the player to
fill.

#### Scenario: Over planned load

- **WHEN** a character with Normal load carries items totalling 6
- **THEN** the sheet warns that the load exceeds 5, and the character still saves

#### Scenario: Mule

- **WHEN** a character with the Mule ability plans Normal load
- **THEN** the load limit is 7

### Requirement: Coin, Stash and XP

The sheet MUST hold:

- coin as a `number` from 0 to 4;
- stash as a `number` from 0 to 40;
- one xp track per attribute (Insight, Prowess, Resolve), each a `number`
  from 0 to 6;
- a playbook xp track, a `number` from 0 to 8.

All of these MUST be drawn as pips. The sheet MUST show:

- the SRD's two generic xp triggers, as fixed text in the layout;
- a `textarea` for the playbook's own xp trigger, which the player copies from
  their book;
- the stash tier (Poor soul, Meager, Modest or Fine) as a computed value from
  the SRD's stash bands 0-10, 11-20, 21-39 and 40.

#### Scenario: Stash tier

- **WHEN** a character's stash is 25
- **THEN** the sheet shows the stash tier Modest

### Requirement: Identity and Relationships

The sheet MUST hold the following:

- name and alias;
- playbook, as a free `text` field, because the SRD defines no playbooks;
- look, heritage and background, as free text;
- a `list` of friends and rivals, with a name and a close/rival choice;
- notes.

The sheet MUST NOT offer the core book's heritages (Akoros, Skovlan and so
on) or its playbook names as options, because they are outside the SRD.

#### Scenario: Any playbook

- **WHEN** a player types "Cutter" as the playbook
- **THEN** it is stored as text, and nothing on the sheet depends on its value

### Requirement: Special Abilities

The sheet MUST declare a content type `ability` with the properties `name`
and `description`, and MAY add a short `summary`. It MUST hold the
character's abilities as a `content_list` named `abilities` with
`allow_freeform` set, so the player can add their playbook's own abilities
from their book. Per SPEC-0001 "Works With No Content Installed", the sheet
MUST work with the pack absent.

#### Scenario: Playbook ability not in the pack

- **WHEN** a player wants their playbook's starting ability, which the SRD does not contain
- **THEN** they add it to their abilities as a custom entry with its name and description

### Requirement: SRD Abilities Pack

The pack MUST be published as `content-packs/forged-in-the-dark-srd/` with:

- `"schema_id": "forged-in-the-dark"`;
- `"license": "CC-BY-3.0"`;
- the attribution from "Licence Attribution";
- one content file, `ability.json`, holding the SRD's generic character
  special abilities and nothing else.

Crew special abilities and crew upgrades MUST NOT be in the pack. They belong
to the later crew sheet. The pack MUST follow the content pack rules
documented in [`content-packs/README.md`](../../../../content-packs/README.md):

- a `_meta.json`;
- ids that are permanent and unique across the pack;
- a README listing the source, the commit it was converted from, and the
  entry count.

#### Scenario: Pack installed

- **WHEN** a server installs the sheet and the pack
- **THEN** a player can pick Battleborn, Mule or Vigorous into their abilities, and each shows its SRD text

#### Scenario: Crew ability

- **WHEN** the converter meets a crew special ability such as Deadly
- **THEN** it is not written to the pack

### Requirement: Setting Material Excluded

The pack MUST carry SRD text only. The converter MUST hold a denylist of
setting names:

- Duskwall and Doskvol;
- the Shattered Isles;
- Akoros, Skovlan, Iruvia, Severos, Tycheros and the Dagger Isles.

It MUST stop with an error naming the entry if any ability's text contains
one of those names, so a person decides what to do. It MUST NOT drop the
entry silently. The denylist MUST be data in the converter, not logic, and
the pack README MUST list it.

#### Scenario: Setting name found

- **WHEN** an ability's description mentions Doskvol
- **THEN** the converter exits non-zero naming the ability and the term, and writes no pack file

### Requirement: Committed, Reproducible Converter

The pack MUST be generated by
`scripts/forged-in-the-dark/import_srd.py`, which:

- uses only the Python standard library;
- reads a local checkout of
  [`amazingrando/blades-in-the-dark-srd-content`](https://github.com/amazingrando/blades-in-the-dark-srd-content),
  whose path it takes as an argument, and makes no network calls;
- parses the special abilities out of `Blades-in-the-Dark-SRD.md`;
- writes `ability.json` in full, in a fixed order, as UTF-8.

Running it twice on the same input MUST produce byte-identical output. The
pack README MUST give the clone and converter commands and the commit used.

Before the pack is published, the converter's output MUST be checked against
the SRD on bladesinthedark.com, which takes precedence wherever the two
differ.

#### Scenario: Regeneration is stable

- **WHEN** the converter runs twice on the same checkout
- **THEN** `ability.json` is byte-identical both times

#### Scenario: Wrong checkout

- **WHEN** the converter is given a directory without `Blades-in-the-Dark-SRD.md`
- **THEN** it exits non-zero naming the missing file, and writes nothing

### Requirement: Layouts

The desktop layout MUST be a custom layout with these tabs:

- **Character:** identity, actions and attributes, stress, trauma, harm and
  armor;
- **Abilities & XP:** abilities, xp tracks and triggers;
- **Gear & Notes:** load, items, coin, stash, friends, vice and notes.

The phone layout MUST follow SPEC-0001 "Phone Layout". Its tabs MUST have
one-word titles (Main, Actions, Harm, Abilities, Gear, Notes, or close to
that), and it MUST place every value the desktop layout shows.

The `<g-repeat>` and `<g-pips>` structures MUST be written so that
`wicked-ones` can copy them with only renames. "Design" records which parts
are engine and which are Blades-specific.

#### Scenario: Every value reachable on a phone

- **WHEN** `scripts/check_sheet_layouts.py` runs
- **THEN** it reports no field the desktop layout places that the phone layout leaves out

### Requirement: Catalogue Registration

The change MUST:

- regenerate and commit `character-sheets/index.json` and
  `content-packs/index.json`;
- add the sheet and the pack to the tables in `character-sheets/README.md`,
  `content-packs/README.md` and the repository's `README.md`.

The sheet and the pack MUST pass the `validate` and `grimoire-contract` CI
jobs. Per ADR-0004, they go upstream as a single PR on their own, with the
fork-only files stripped.

#### Scenario: Contract job

- **WHEN** the PR adding the sheet and the pack runs CI
- **THEN** `validate` and `grimoire-contract` both pass

### Requirement: Error Handling Standards

The converter MUST stop with a non-zero exit and one line naming the problem,
before it writes any file, in each of these cases:

- a missing or unreadable input;
- a special abilities section it cannot find;
- an ability with no description;
- a setting-name hit.

#### Scenario: SRD layout changed

- **WHEN** the converter cannot find the special abilities heading in the SRD markdown
- **THEN** it exits non-zero naming the heading it looked for, rather than writing an empty pack

## Security Requirements

The sheet and the pack add no HTTP surface. Every topic below is governed by
[SPEC-0001](../character-sheet-format/spec.md) "Security Requirements", which
applies to every sheet. This capability does not change that baseline.

### Authentication

Per SPEC-0001 § Authentication. There are no endpoints. The sheet and the
pack are static files, published through the catalogue indexes and checked
by digest on install. No deviation.

| Endpoint | Auth | Justification |
|----------|------|---------------|
| (none: static files in `character-sheets/index.json` and `content-packs/index.json`) | Public | The repository is the public add-on registry, and files are checked by digest on install |

### Rate Limiting

Per SPEC-0001 § Rate Limiting. Not applicable: Grimoire owns it. No
deviation.

### Security Headers

Per SPEC-0001 § Security Headers. The layout and stylesheet allowlists
contain rendering. No deviation.

### Request Body Size Limits

Per SPEC-0001 § Request Body Size Limits. No deviation.

### CSRF Protection

Per SPEC-0001 § CSRF Protection. There are no forms or state-changing
endpoints. No deviation.

### Redirect Validation

Per SPEC-0001 § Redirect Validation. Only relative or `https:` URLs are
used. No deviation.

## Accessibility Requirements

The sheet MUST follow SPEC-0001 "Accessibility Requirements". Grimoire meets
WCAG 2.1 AA for the page and for the controls it draws, and the sheet's
layouts and stylesheets are responsible for the rest:

- Every `<g-pips>` track MUST have a visible caption or a `label`.
- Both layouts SHOULD place a caption, row heading or column header beside
  every field drawn with `label=""`.
- Both stylesheets MUST take their colours from the app's theme tokens.
