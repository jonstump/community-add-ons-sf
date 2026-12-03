---
status: implemented
date: 2026-12-02
---

# SPEC-0001: Character Sheet Format

## Overview

A character sheet is a declarative description of one game's character record:
the **fields** a character stores, the **computed** values worked out from them,
the **content types** it picks catalog entries from, and the **layouts** that
draw it. Grimoire interprets the sheet; nothing in it executes. Sheets in this
repository are published through `character-sheets/index.json`, and a user
installs one for their own account with no admin approval.

This spec records the format as it is built today (the authoritative reference is
[`docs/character-sheets.md`](../../../character-sheets.md), the machine-readable
contract is [`schema/character-sheet.schema.json`](../../../../schema/character-sheet.schema.json))
so that new sheets - starting with Starfinder 2E - follow the same rules as the
thirteen that exist. It is game-agnostic: requirements specific to one game
belong in that game's own spec, which declares `requires: [SPEC-0001]`.

Content packs, which supply the entries a sheet's catalog fields pick from, are
specified separately in [SPEC-0002](../content-packs/spec.md).

## Requirements

### Requirement: Sheet Package Layout

A sheet MUST live in its own directory `character-sheets/<id>/` holding a JSON
document named `<id>.json`. A custom layout SHOULD be kept in sibling files
`<id>.html` and `<id>.css` rather than inlined as `layout_html` / `styles`
strings; a phone layout, when present, MUST be `<id>.mobile.html` with an
OPTIONAL `<id>.mobile.css`, unless the sheet names its files explicitly with
`layout_file`, `styles_file`, `mobile_layout_file` or `mobile_styles_file`. A
sheet SHOULD have a `README.md` recording where its licence wording came from
and anything a maintainer needs to know. The sheet document in this repository
MUST be JSON (not YAML).

#### Scenario: Sidecar layout found by convention

- **WHEN** `character-sheets/starfinder-2e/` holds `starfinder-2e.json`, `starfinder-2e.html` and `starfinder-2e.css` and the JSON sets no `layout_file`
- **THEN** the build treats the HTML and CSS as the sheet's layout and stylesheet and records a separate digest for each in the index

#### Scenario: Named sidecar is missing

- **WHEN** a sheet sets `"layout_file": "main.html"` and no such file exists in its directory
- **THEN** the build fails with an error naming the sheet and the missing file

### Requirement: Sheet Identity and Versioning

A sheet's `id` MUST match `^[a-z0-9]+([-_][a-z0-9]+)*$` and MUST equal its
directory name. Characters store the id, so a published sheet's `id` MUST NOT
change; a replacement MUST be published under a new id. Every sheet MUST carry a
semver `version`, and every change to a published sheet - its JSON or any of its
layout or stylesheet files - MUST raise it. A sheet that needs a Grimoire
feature newer than the oldest supported release SHOULD set
`grimoire_min_version`; a sheet MUST NOT set it otherwise.

#### Scenario: Id does not match directory

- **WHEN** `character-sheets/starfinder-2e/starfinder-2e.json` declares `"id": "sf2e"`
- **THEN** the build fails with "id 'sf2e' does not match directory 'starfinder-2e'"

#### Scenario: Layout-only change

- **WHEN** a contributor changes only `pathfinder-2e.mobile.html`
- **THEN** the sheet's `version` is raised in the same change, so installed copies are offered the update

### Requirement: Licensing and Attribution

A sheet that carries licensed content MUST set `license`, `license_url` and
`attribution`. `attribution` MUST reproduce the licence's required wording
character for character, and the sheet's README SHOULD record where that wording
came from. A sheet MUST NOT include artwork, page scans or logos from a
published book. When a game has no open licence, the sheet SHOULD ship structure
only (fields and layout) and leave rules text to the player.

#### Scenario: Licence without attribution

- **WHEN** a sheet sets `"license": "ORC"` but no `attribution`
- **THEN** the build fails, stating that a licensed sheet must carry the credit Grimoire displays

### Requirement: Field Declarations

`fields` MUST be an object keyed by field name; each name MUST start with a
letter or `_` and contain only letters, digits and underscores. Each field's
`type` MUST be one of `text`, `textarea`, `number`, `checkbox`, `select`,
`multiselect`, `list`, `content_ref`, `content_list` or `image` (default
`text`). A `select` or `multiselect` MUST declare non-empty `options`. A `list`
MUST declare `columns`, each with a `key` and a type other than `list`. A
`content_ref` or `content_list` MUST declare `content_type`. An `image` field
MUST be a top-level field only, MUST NOT take `default` or `default_from`, and
MUST NOT be read by any formula. Numeric `min` / `max` clamp a value; they MUST
NOT be relied on to reject one.

#### Scenario: Select without options

- **WHEN** a sheet declares `"armor_prof": { "type": "select" }` with no `options`
- **THEN** the build fails with "select field 'armor_prof' has no options"

#### Scenario: Out-of-range number

- **WHEN** a player enters 25 in a field with `"max": 20`
- **THEN** Grimoire saves 20 rather than refusing to save the character

### Requirement: Catalog Fields Store References

A `content_ref` or `content_list` field MUST store a reference
(`{ "_ref": <entry id>, "_source": <source>, "_per": {...} }`), never a copy of
the entry, so a corrected entry reaches every character that picked it. A
reference to an entry that is not installed MUST still save and open, shown as
missing. A sheet that needs players to add entries the catalog lacks SHOULD set
`allow_freeform`, which stores the entry inline as `{ "_inline": true, ... }`.
A player's `_per` notes MUST take precedence over the entry's own values when a
formula reads the entry.

#### Scenario: Pack removed after a pick

- **WHEN** a character picked `fireball` and the pack supplying it is uninstalled
- **THEN** the character still opens and the pick is shown as not installed, and it reads correctly again once the entry returns

### Requirement: Computed Values

`computed` MUST be an object keyed by name, each entry a `formula` and a
`label`. A computed name MUST NOT also be a field name. Computed values MUST NOT
be stored; they are worked out each time the sheet is read, in as many passes as
the dependency chain needs (up to 12). The player MUST be able to override any
computed value, and values built on it MUST follow the override. A formula that
names a field or computed value the sheet does not declare MUST be refused at
install.

#### Scenario: Formula fix reaches existing characters

- **WHEN** a sheet update corrects the formula for `class_dc`
- **THEN** every existing character shows the corrected value without any data migration

### Requirement: Formula Language

Computed values, `default_from`, `visible_if`, validator rules and the layout
`test` / `visible_if` attributes MUST all use the single formula language
defined in the reference: arithmetic, comparison, `and`/`or`/`not`, `?:`,
literals, names of fields and computed values, and calls to the closed function
set (numbers, text and logic, `list`, catalog). A formula calling any other
function MUST be refused at install. Formulas MUST be parsed, never evaluated as
code. An empty or unknown value MUST read as 0 in arithmetic, and division by
zero MUST give 0, so a half-filled sheet still draws. A sheet MUST NOT depend on
a function that does not exist; a game that needs one is a request for a general
Grimoire capability, not a workaround in the sheet.

#### Scenario: Unknown function

- **WHEN** a computed value's formula calls `lookup(level_table, level)`
- **THEN** Grimoire refuses to install the sheet, naming the formula and the unknown function

#### Scenario: Level box mid-edit

- **WHEN** the player clears the `level` field while typing
- **THEN** formulas using `level` read it as 0 and the sheet keeps drawing

### Requirement: Defaults From Picks

A value a player might reasonably set themselves MUST be modelled as a field
with `default_from`, not as a computed value. `default_from` MUST read fields
only - never computed values or `image` fields - and an empty result MUST fall
back to the field's `default`. A `list` column's `default_from` MUST NOT read
another column that has a `default_from`, and a `checkbox` column MUST NOT have
one.

#### Scenario: Speed from ancestry

- **WHEN** `speed` declares `"default": 25, "default_from": "ref(ancestry, 'speed')"` and no ancestry is picked
- **THEN** the field shows 25, and once an ancestry is picked it shows the ancestry's speed marked auto, which the player may type over

### Requirement: Validators Warn Only

A validator MUST state as its `rule` what should hold, with a `message` shown
when it does not, an OPTIONAL `field` to attach to, and `severity` of `warning`
(default) or `error`. No validator MAY block saving. A validator about a single
field SHOULD name that `field`, so it waits while the field is hidden.

#### Scenario: Illegal build saved

- **WHEN** a level-1 character has an attribute modifier above +4 and the sheet's validator flags it
- **THEN** the warning is shown and the character still saves

### Requirement: Content Type Declarations

Every catalog field's `content_type` MUST name a key of `content_types`. Each
content type MUST declare `fields` (ordinary field definitions); `identity_field`
defaults to `name`, and every key naming a property (`sort_default`,
`search_fields`, `filter_fields`, `filter_depends`, `compact_display`
placeholders) MUST name a declared property. A sheet MUST declare every property
that any formula, `on_pick` rule or `display_columns` entry reads, because an
undeclared property is dropped when a pack loads.

#### Scenario: Rule reads an undeclared property

- **WHEN** an `on_pick` rule grants from `skill_options` but the `class` content type does not declare `skill_options`
- **THEN** Grimoire refuses to install the sheet, naming the rule and the missing property

### Requirement: Pick Rules

A `content_ref` MAY carry up to 20 `on_pick` rules. Each rule MUST have exactly
one verb (`grant` or `choose`) whose value is a target field on the character;
every other key MUST name a property of the picked entry. A rule MUST NOT target
its own field. Everything a pick adds MUST be removed when the pick changes, and
nothing the player added themselves MAY be removed.

#### Scenario: Changing class

- **WHEN** a player picks a class that grants two features, adds a third feature by hand, then changes class
- **THEN** the two granted features are removed and the hand-added one remains

### Requirement: Works With No Content Installed

Every sheet MUST be usable with no content pack installed: `ref()` reads as
empty, a `default_from` falls back to its `default`, a pick with nothing behind
it does nothing, and catalog fields players must fill SHOULD set
`allow_freeform` so entries can be typed in.

#### Scenario: Fresh install without the pack

- **WHEN** a user installs `pathfinder-2e` on a server with no PF2E pack and creates a character
- **THEN** the sheet draws, every computed value is a number, and the player can type an ancestry, class and feats as freeform entries

### Requirement: Record and Arithmetic, Not Procedure

A sheet MUST hold the character's record and the arithmetic derived from it. It
MUST NOT attempt to run the game's creation procedure (rolls, lifepaths,
priority tables). Anything automatic MUST be overridable by the player. Nothing
in the engine MAY be specific to one game: a need the format cannot express
SHOULD be raised as an issue for a general Grimoire capability.

#### Scenario: Game needs a missing capability

- **WHEN** a sheet author needs a per-level lookup table the formula language cannot express
- **THEN** the sheet uses the nearest expressible form (e.g. a ternary chain or a `default_from` the player can override) and an issue is opened for a general capability, rather than adding game-specific behaviour

### Requirement: Custom Layout Language

A custom layout MUST be HTML built only from the allowed tags and attributes and
the `g-` directives (`g-field`, `g-computed`, `g-value`, `g-label`,
`g-section`, `g-if`, `g-repeat`, `g-tabs`/`g-tab`, `g-option`, `g-tier`,
`g-pips`, `g-portrait`) listed in the reference. It MUST NOT contain `script`,
`style`, `iframe`, `object`, `embed`, `svg`, `math`, `template`, `form` or any
form control, any `on*` attribute, a `style` attribute, or a `src`/`href` that
is neither relative nor `https:`. A layout naming a field or computed value the
sheet does not declare MUST be refused at install. Each cell of a repeated row
SHOULD be its own element.

#### Scenario: Layout with a form control

- **WHEN** a layout contains `<input type="number">`
- **THEN** Grimoire refuses to install the sheet; the layout uses `<g-field>` instead

### Requirement: Scoped Stylesheet

A sheet's stylesheet MUST use only the allowed properties, value functions and
at-rules (`@media`, `@supports`, `@container`, `@layer`). It MUST NOT use
`position`, `transform`, `z-index`, animation, `@import`, `@font-face`,
`@keyframes`, `url()` or `image-set()`. Every selector is scoped to the sheet;
`&` MAY only start a selector and MUST step down into the sheet. A stylesheet
SHOULD use the app's theme tokens (`var(--text)`, `var(--bg-card)`, ...) so the
sheet follows the reader's light or dark theme.

#### Scenario: Stylesheet loads a font

- **WHEN** a stylesheet contains `@font-face`
- **THEN** Grimoire refuses to install the sheet

### Requirement: Phone Layout

Every sheet in this repository MUST ship a phone layout (`<id>.mobile.html`,
OPTIONAL `<id>.mobile.css`) in the same layout language and CSS subset as the
regular layout. Every field and computed value the regular layout shows MUST
have a place in the phone layout. The phone stylesheet MUST stand on its own
without the regular one. A `.mobile.css` without a `.mobile.html` MUST fail the
build. The phone layout SHOULD use more tabs with one-word titles, one column
first, controls about 44px tall and no row wider than four or five columns.

**Exception:** `pendragon-6e` came from upstream without a phone layout. It is
outside this fork's Starfinder 2E scope, so it is recorded here and left as it
is. Every sheet this fork adds or changes MUST still ship a phone layout.

#### Scenario: Phone stylesheet without phone layout

- **WHEN** a sheet directory holds `starfinder-2e.mobile.css` but no `starfinder-2e.mobile.html`
- **THEN** the build fails, asking for the mobile layout or `mobile_layout_file`

#### Scenario: Field added to one layout

- **WHEN** a sheet update adds a field to the desktop layout
- **THEN** the same update places it in the phone layout

### Requirement: Compatible Evolution

A published sheet MUST NOT remove or rename a field that characters store.
Adding fields, adding content types and correcting formulas are always
permitted.

#### Scenario: Renaming a field

- **WHEN** a contributor wants to rename `hp_max` to `max_hp`
- **THEN** the rename is rejected in review; the sheet keeps `hp_max` (optionally relabelled) because existing characters store values under it

### Requirement: Sheet Limits

A sheet MUST stay within the reference's limits: 1000 fields, 1500 computed
values, 200 validators, 50 content types, 20 columns and 500 rows per `list`,
20 `on_pick` rules per field, a `choose` count of 1-20, layout HTML of 256 KiB /
8000 elements / 64 levels deep, a 128 KiB stylesheet and a 512 KiB document.

#### Scenario: Oversized layout

- **WHEN** a layout file exceeds 256 KiB
- **THEN** Grimoire refuses to install the sheet

### Requirement: Build Validation and Publication

`python3 scripts/build_index.py` MUST validate every sheet against
`schema/character-sheet.schema.json` (Draft 2020-12, with `$schema` removed
first) and enforce: the `id` matches the directory; every `select` has options;
a licensed sheet has `attribution`; every named or conventional sidecar file
resolves; a phone stylesheet has a phone layout. It MUST then write
`character-sheets/index.json` with each sheet's `sha256` and a digest for each
sidecar file. The index MUST be committed with the sheet, and CI MUST fail when
the committed index is stale (`build_index.py --check`). Because the build does
not run Grimoire's own validator, a new or changed sheet MUST also pass the
`grimoire-contract` CI job, which loads it through Grimoire's real validator.

#### Scenario: Index not rebuilt

- **WHEN** a PR changes `pathfinder-2e.json` without re-running `build_index.py`
- **THEN** the `validate` job fails because the committed index's digest is stale

#### Scenario: Formula Grimoire cannot parse

- **WHEN** a sheet passes `build_index.py` but contains a formula Grimoire's parser rejects
- **THEN** the `grimoire-contract` job fails

## Security Requirements

<!-- Governing: SDD plugin security-by-default template. This capability is a
     data format, not a server: it defines no HTTP endpoints. Each topic states
     what applies here and where the HTTP concern is owned instead. -->

### Authentication

This capability defines no endpoints. Installing and serving sheets is
Grimoire's surface; a sheet installs per user and changes nothing anyone else
sees. No endpoint table applies.

| Endpoint | Auth | Justification |
|----------|------|---------------|
| (none - static files published through `character-sheets/index.json`) | Public | The repository is the public add-on registry; every file is published for anyone to read and is integrity-checked by digest on install |

### Rate Limiting

Not applicable: the capability serves no requests. Grimoire owns any rate
limiting on its install endpoints.

### Security Headers

Not applicable to this capability's files. The equivalent protection for a sheet
is containment of what it may render: a layout MUST NOT carry script, frames,
embedded objects, SVG, forms or event attributes, and a stylesheet MUST NOT
load remote resources (`url()`, `@import`, `@font-face`) or escape its box
(`position`, `transform`, `z-index`) - see "Custom Layout Language" and "Scoped
Stylesheet".

### Request Body Size Limits

The sheet's own size limits bound what Grimoire parses: a 512 KiB document,
256 KiB / 8000-element layout, 128 KiB stylesheet - see "Sheet Limits".

### CSRF Protection

Not applicable: the capability has no state-changing endpoints. A layout cannot
contain a `form` or form control, so a sheet cannot forge one.

### Redirect Validation

Not applicable: no redirects. A layout's `src`/`href` MUST be relative or
`https:`, so a sheet cannot reference `javascript:` or `data:` URLs.

## Accessibility Requirements

A sheet is drawn inside Grimoire's character page, and every `g-` directive
draws one of Grimoire's own controls. WCAG 2.1 AA for that page and its
controls - landmarks, control roles and names, keyboard handling, focus, live
updates and dialogs - is therefore Grimoire's to meet, not the sheet's. A sheet
cannot add landmarks or dialogs of its own. A sheet author owns only what the
layout and stylesheet add:

- **Names beside values.** A field placed with `label=""` SHOULD sit beside
  visible text that names it (a caption, a row heading or a column header).
- **Text with no words.** Text that is only a symbol standing for a word SHOULD
  carry `aria-label` naming it. `role` and `aria-label` are allowed on any tag
  (see "Custom Layout Language").
- **Colour and contrast.** A stylesheet SHOULD take text and background colours
  from the app's theme tokens (see "Scoped Stylesheet"), so contrast follows the
  user's theme. A value SHOULD NOT be shown by colour alone.
- **Reading order.** A layout's markup order SHOULD follow the order the sheet
  is read in, so keyboard and screen-reader order match what is shown.
- **Touch size.** Phone controls follow "Phone Layout" (about 44px tall).

#### Scenario: Unlabelled field in a table row

- **WHEN** a layout places `hp_max` with `label=""` inside a row of hit point boxes
- **THEN** a caption such as "Max" sits beside or above it in the same row
