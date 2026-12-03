---
status: draft
date: 2026-12-02
requires: [SPEC-0001]
---

# SPEC-0004: Starfinder 2E Starship Sheet

## Graph Edges

- **Requires:** [SPEC-0001](../character-sheet-format/spec.md) — the `starfinder-2e-starship` sheet is a sheet in that format

## Overview

Adds a sheet for a Starfinder Second Edition starship, as *Starfinder Tech
Core*'s tactical starship combat rules define one. A starship is not a
character, so this is its own sheet next to the `starfinder-2e` character
sheet ([SPEC-0003](../starfinder-2e/spec.md), which lists starships as out of
scope).

A ship's numbers come from its **frame** (Bulwark, Explorer or Skirmisher) and
its **level**: Tech Core gives each frame a twenty-level table of Hull Points,
Shield Points, AC, Fortitude, Reflex, Will and Speed. Crew contribute through
**battle stations** they helm. The pilot's console can raise AC to the pilot's
Piloting DC and adds item bonuses to AC and Reflex. In a fight the ship tracks
Hull and Shield Points, a **compromised** value from 1 to 10 at 0 Hull Points,
and a **wrecked** value afterwards.

What the sheet records follows the fields of Paizo's printed starship sheet,
and the filled-in example of it that Tech Core prints (a level-1 Explorer). The
rules follow the Tech Core text, as published on Archives of Nethys
(<https://2e.aonsrd.com/rules/1329>). Foundry VTT has no starship data, so
nothing here is generated from Foundry, and no rules text is published.

## Requirements

### Requirement: Sheet Identity

The sheet MUST be published as
`character-sheets/starfinder-2e-starship/starfinder-2e-starship.json` with:

- `"id": "starfinder-2e-starship"` and `"system": "Starfinder 2e"`;
- an initial `version` of `1.0.0` and `"author": "jonstump"`;
- `"license": "ORC"`, `license_url` `https://paizo.com/orclicense`, and an
  `attribution` as the `starfinder-2e` sheet carries.

The sheet MUST ship `.html`, `.css`, `.mobile.html` and `.mobile.css` files and
a `README.md`. The README MUST:

- record the rules source (*Starfinder Tech Core*, tactical starship combat);
- give the licence wording's source;
- explain where each computed value comes from.

The sheet MUST NOT reproduce Paizo artwork, logos, or the printed sheet's
layout, shapes or trade dress. Only the set of values the printed sheet
records MAY inform the fields.

#### Scenario: Sheet published

- **WHEN** `python3 scripts/build_index.py` runs after the sheet is added
- **THEN** `character-sheets/index.json` lists `starfinder-2e-starship` with a digest for the JSON and each layout and stylesheet file, and the build reports no errors

### Requirement: Ship Identity

The sheet MUST record:

- the ship's name, as its `name_field`;
- a free-text class or model line;
- the player's name;
- the ship's level, from 1 to 20;
- the frame, as a `select` of Bulwark, Explorer, Skirmisher and Other.

The sheet MUST also record traits, defaulting to `Medium, Tech`, and immunities,
defaulting to Tech Core's standard starship immunities:

- bleed, death effects, disease, drained, fatigued, paralyzed, poison,
  sickened, spirit, vitality and void;
- doomed and unconscious.

Both are editable text, and resistances are a free-text field.

#### Scenario: New ship

- **WHEN** a player creates a starship and picks no frame
- **THEN** the sheet saves, with the frame set to Other and every frame-derived value empty for the player to fill

### Requirement: Frame Statistics

The following MUST be `default_from` fields filled from the frame and level by
Tech Core's frame tables, and the player MUST be able to override each one:

- Hull Points maximum and Shield Points maximum;
- frame AC;
- base Fortitude, Reflex and Will;
- Speed in zones.

Sensor range in zones MUST default to the frame's level-1 value (Bulwark 5,
Explorer 6, Skirmisher 4) and stay editable. The tables give no later values.
Expansion bay slots MUST default to the frame's count (4 for each frame) and
stay editable.

With frame Other, none of these values may be filled. Current Hull Points and
current Shield Points MUST default to their maximums.

#### Scenario: Bulwark at level 5

- **WHEN** a player sets frame Bulwark and level 5
- **THEN** Hull Points max is 92, Shield Points max is 31, frame AC is 21, Fortitude +14, Reflex +13, Will +13 and Speed 2 zones, each marked auto

#### Scenario: Explorer at level 1, as the book's example

- **WHEN** a player sets frame Explorer and level 1
- **THEN** Hull Points max is 24, Shield Points max is 11, frame AC is 15, Fortitude +8, Reflex +6, Will +9, Speed 3 zones and expansion bay slots 4, each marked auto

#### Scenario: Level up

- **WHEN** the same ship goes to level 6
- **THEN** the defaults become 108 HP, 36 SP, AC 22, Fortitude +15, Reflex +14, Will +14, except any value the player had overridden

### Requirement: Armor Class

AC MUST be computed as the **higher** of frame AC and the helming pilot's
Piloting DC. It then MUST add:

- the pilot's console Helmed AC bonus, an item bonus;
- one circumstance bonus: the higher of the Evade bonus and the cover bonus.

AC MUST use the frame AC when no Piloting DC is entered. The sheet MUST hold:

- **Piloting DC:** a number field, empty by default.
- **Evade:** a `select` of none, +1 and +2.
- **Cover:** a checkbox, with an editable cover bonus that defaults to 4, the
  value Paizo's printed sheet gives cover.
- **Helmed AC bonus:** a `default_from` field following the pilot's console's
  grade at the ship's level:
  - +0 below level 5;
  - +1 from level 5;
  - +2 from level 11;
  - +3 from level 18.

#### Scenario: Pilot higher than frame

- **WHEN** a level-5 Bulwark (frame AC 21) has a pilot with Piloting DC 23, no Evade and no cover
- **THEN** AC is 23 + 1 (Helmed AC bonus) = 24

#### Scenario: Circumstance bonuses do not stack

- **WHEN** the same ship Evades for +2 and is also in cover (+4)
- **THEN** AC is 23 + 1 + 4 = 28, not 30

### Requirement: Saving Throws

Fortitude, Reflex and Will MUST each be computed as the frame's base value plus
a Helmed bonus for that save. Each Helmed bonus is a field the player can
override.

The Reflex Helmed bonus MUST default from the pilot's console's grade at the
ship's level:

- +0 below level 8;
- +1 from level 8;
- +2 from level 14;
- +3 from level 18.

The Fortitude and Will Helmed bonuses default to 0. Reflex MUST also add the
cover bonus while the cover checkbox is set. The sheet MUST show each save as a
signed modifier.

#### Scenario: Reflex in cover

- **WHEN** a level-8 Explorer (Reflex +16) is in cover with the default bonus
- **THEN** Reflex is +16 + 1 + 4 = +21

### Requirement: Hull, Shields and Damage State

The sheet MUST track:

- **Hull Points:** maximum and current.
- **Shield Points:** maximum and current.
- **Compromised:** a value from 0 to 10.
- **Wrecked:** a value of 0 or more.

While compromised is above 0, the sheet MUST show the recovery flat check
DC, computed as 10 + compromised. The sheet MUST warn when compromised reaches
10 that the ship is destroyed. The warning is a validator: the character still
saves.

#### Scenario: Compromised check

- **WHEN** a ship is compromised 3
- **THEN** the sheet shows a recovery DC of 13

#### Scenario: Destroyed

- **WHEN** compromised is set to 10
- **THEN** the sheet warns that the ship is destroyed

### Requirement: Battle Stations

Battle stations MUST be a `list` the player fills, one row per station, with
these columns:

- **station type:** a `select` of Pilot's Console, Gunnery, Generator, Scanners,
  Drone Console, Magic Conduit and Other;
- **station name or model:** text;
- **P:** the station's number, short text, as the book's example numbers its
  stations 1, 2, 3 and on;
- **default:** a checkbox for a frame's fixed station;
- **grade:** a `select` from Commercial to Paragon;
- **upgrades:** text;
- **default upgrade:** text, which only a default station has. Grimoire has no
  per-row `visible_if` for a plain `list` column, so the sheet's layouts MUST
  show it only on rows whose default checkbox is set (a `<g-if>` on the row
  inside the stations' `<g-repeat>`).

The **grade** column MUST be a per-row `default_from`, worked out from the row's
station type and the ship's level, along one of two tracks:

| Track | Stations | Commercial | Tactical | Advanced | Superior | Elite | Ultimate | Paragon |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Weapons | Gunnery, Drone Console | 1 | 2 | 4 | 10 | 12 | 16 | 19 |
| Systems | Generator, Magic Conduit, Pilot's Console, Scanners | 1 | 2 | 5 | 8 | 11 | 14 | 18 |

The numbers are the ship level at which each grade starts. A row of type Other
MUST get no default grade.

A gunnery row MUST also record its weapon's damage, range and traits. The
station list MUST NOT limit the number of rows below the format's own
row limit.

#### Scenario: The book's example stations

- **WHEN** a player enters a level-1 Explorer's stations: Pilot's Console and Generator as default rows, the Generator with the default upgrade "Shielding overhaul", and Gunnery, Magic Conduit, Gunnery and Scanners as customizable rows
- **THEN** every row's grade shows Commercial, marked auto, and the default upgrade shows only on the two default rows

#### Scenario: Station grade follows level

- **WHEN** a level-10 ship has a Gunnery row and a Pilot's Console row with grade left empty
- **THEN** the gunnery shows Superior and the pilot's console shows Superior, both marked auto; at level 11 the pilot's console becomes Elite and the gunnery stays Superior

### Requirement: Expansion Bays

Expansion bays MUST be a `list` with a name, notes and a **free** checkbox for
each bay. A free bay (such as comfortable crew quarters) takes no slot. The
sheet MUST show the slots used, counting bays not marked free, against the
expansion bay slots from "Frame Statistics". A validator MUST warn when more
slots are used than the ship has. The character still saves.

#### Scenario: Recording a bay

- **WHEN** a player adds a medical bay with a note about its downtime activity
- **THEN** the bay appears in the list and the sheet shows 1 of 4 slots used

#### Scenario: The book's example bays

- **WHEN** a level-1 Explorer records crew quarters marked free, then passenger quarters, a data center, a fabrication lab and a holo den
- **THEN** the sheet shows 4 of 4 slots used, with no warning

#### Scenario: Too many bays

- **WHEN** a fifth bay not marked free is added to that ship
- **THEN** the sheet shows 5 of 4 slots used and warns

### Requirement: Generated Frame Formulas

The frame-table and grade formulas MUST be produced by a committed,
stdlib-only generator under `scripts/starfinder-2e-starship/`. The generator
holds the Tech Core frame tables as data, citing their source (book and
section), and writes the formulas into the sheet. Running it twice MUST leave
the sheet byte-identical.

Every generated formula MUST stay within Grimoire's expression limits: 64
levels deep and 20,000 characters. A per-level lookup MUST therefore be a
balanced comparison on level, not a twenty-deep chain.

#### Scenario: Regeneration is stable

- **WHEN** a maintainer runs the generator twice
- **THEN** `git status` shows no change to the sheet

#### Scenario: Within limits

- **WHEN** Grimoire's contract tests load the sheet
- **THEN** every formula parses, and the sheet computes on an empty ship

### Requirement: Works Without Content

The sheet MUST work with no content pack installed and MUST NOT declare
content types in v1. Every value a frame or level supplies MUST remain
editable, so homebrew frames, other books and errata are entered by hand.

#### Scenario: Homebrew frame

- **WHEN** a player sets frame Other and types every statistic
- **THEN** AC, saves and the damage state compute from the typed values

### Requirement: Layouts

The desktop layout MUST present the ship as tabs. The phone layout MUST follow
SPEC-0001 "Phone Layout", with one-word tab titles (Ship, Defense, Stations,
Bays, Notes, or close to it), and MUST place every value the desktop layout
shows. On the phone, battle stations MUST show as cards, not wide table rows.
Both layouts MUST place the Helmed bonuses, Evade and cover beside the values
they change.

#### Scenario: Station on a phone

- **WHEN** a player opens the Stations tab on a phone
- **THEN** each station is a card showing its number (P), type, grade, upgrades, its default upgrade if it is a default station, and, for gunnery, its weapon

## Security Requirements

The sheet adds no HTTP surface. Every topic below is governed by
[SPEC-0001](../character-sheet-format/spec.md) "Security Requirements", which
applies to all sheets; this capability does not change that baseline.

### Authentication

Per SPEC-0001 "Security Requirements" § Authentication. There are no endpoints:
the sheet is static files, published through the catalogue index and checked
by digest on install. No deviation.

| Endpoint | Auth | Justification |
|----------|------|---------------|
| (none - static files in `character-sheets/index.json`) | Public | The repository is the public add-on registry; files are digest-checked on install |

### Rate Limiting

Per SPEC-0001 § Rate Limiting: not applicable, since Grimoire owns it. No
deviation.

### Security Headers

Per SPEC-0001 § Security Headers: render containment through the layout and
stylesheet allowlists. No deviation.

### Request Body Size Limits

Per SPEC-0001 § Request Body Size Limits (512 KiB per sheet document). No
deviation.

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
