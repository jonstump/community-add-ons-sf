---
status: implemented
date: 2026-12-02
requires: [SPEC-0001]
---

# SPEC-0002: Content Packs and Their Generator Pipeline

## Graph Edges

- **Requires:** [SPEC-0001](../character-sheet-format/spec.md) — a pack supplies entries for the content types a character sheet declares

## Overview

A content pack is the catalog content - spells, classes, ancestries, feats - a
character sheet's catalog fields pick from. The sheet declares the *shape* of
each content type ([SPEC-0001](../character-sheet-format/spec.md) "Content Type
Declarations"); the pack supplies the entries. Packs are published through
`content-packs/index.json` and installed server-wide by a Grimoire admin. Most
packs are generated from an upstream dataset (Open5e, Foundry VTT's pf2e
system, Forge Steel) by a converter committed under `scripts/`.

This spec records how packs and their converters are built today (reference:
[`content-packs/README.md`](../../../../content-packs/README.md), contract:
[`schema/content-pack.schema.json`](../../../../schema/content-pack.schema.json)),
and adds the build checks discovery found missing: ids unique within each content file,
content files matching the sheet's content types, and pack properties the sheet
actually declares. It is game-agnostic; a game-specific pack (Starfinder 2E
first) is specified in that game's own spec.

## Requirements

### Requirement: Pack Package Layout

A pack MUST live in its own directory `content-packs/<pack_id>/` holding a
`_meta.json` and one JSON file per content type, named `<content_type>.json`
after the sheet's content type key. A pack MUST have a `README.md` recording
where its content came from, how it was converted, and the commands that
regenerate it.

**Exception:** `dnd-5e-srd` came from upstream without a `README.md`. It is
outside this fork's Starfinder 2E scope, so it is recorded here and left as it
is. Every pack this fork adds or changes MUST still have a README.

#### Scenario: Content file per type

- **WHEN** a pack supplies entries for the sheet's `feat` and `spell` content types
- **THEN** it holds `feat.json` and `spell.json` alongside `_meta.json`

### Requirement: Pack Metadata

`_meta.json` MUST validate against `schema/content-pack.schema.json`: `pack_id`,
`schema_id` and `name` are required, and no other keys than those the schema
lists are permitted. `pack_id` MUST match `^[a-z0-9]+([-_][a-z0-9]+)*$` and
MUST equal the directory name. `schema_id` MUST name the sheet the content is
for; it is a loose binding - a pack MAY be installed before its sheet, and
install order MUST NOT matter. A pack SHOULD set a semver `version`, a
`description`, and a `source` label distinguishing its entries from a table's
own (defaulting to `pack_id`). `_meta.json` is maintained by hand; a converter
MUST NOT overwrite it.

#### Scenario: pack_id does not match directory

- **WHEN** `content-packs/sf2e-player-core/_meta.json` declares `"pack_id": "sf2e-core"`
- **THEN** the build fails, naming both the pack_id and the directory

#### Scenario: Pack installed before its sheet

- **WHEN** an admin installs a pack whose `schema_id` sheet is not yet installed by anyone
- **THEN** the install succeeds, and the entries become pickable once the sheet is installed and the pack reloaded

### Requirement: Content Entries

Each content file MUST be a JSON array of objects. Every entry MUST have a
non-empty string `_id`, MAY have `_source` overriding the pack's `source`, and
otherwise MUST carry only properties its content type declares. Text MUST be
plain text with paragraphs separated by a blank line; Markdown and HTML are
shown as typed and MUST NOT be used for formatting. An entry SHOULD carry every
property a sheet formula or `on_pick` rule reads (a class's hit points, a
background's `feat_id`). A list of ids an `on_pick` rule grants MAY be a JSON
list or comma-separated text, matching how the sheet declares the property. A
content file MUST NOT exceed 20,000 entries or 32 MiB.

#### Scenario: Entry without an id

- **WHEN** an entry in `spell.json` has no `_id`
- **THEN** the build fails, naming the file and the entry's position

### Requirement: Unique Permanent Ids

Grimoire keys an entry by its pack, its content type and its `_id`. An `_id`
MUST therefore be unique within its content file. The same id MAY appear under
two content types, or in two packs for one sheet, as when a homebrew pack
replaces an SRD spell. A published `_id` MUST NOT change. A converter that
derives ids from names MUST resolve collisions deterministically (e.g. the
first entry keeps the plain slug, later ones gain a `-<kind>` suffix), and
MUST rewrite every reference to a renamed id within the pack.
`scripts/build_index.py` MUST fail when one content file defines the same
`_id` twice.

A converter MAY keep one id namespace wider than a file (the Foundry converter
keeps one per system run). That is the converter's choice, not a repository
rule, and the build does not check it.

#### Scenario: Same id twice in one file

- **WHEN** `feat.json` contains two entries with `_id: "shield-block"`
- **THEN** the build fails, naming the file and the id

#### Scenario: Same id under two content types

- **WHEN** `feature.json` and `feat.json` in one pack both contain `_id: "shield-block"`
- **THEN** the build passes, because Grimoire keys the two entries by different content types

#### Scenario: Collision resolved at generation

- **WHEN** an upstream ancestry feature and a feat share the name "Shield Block"
- **THEN** the converter gives one the plain slug and the other a suffixed id, and any background `feat_id` pointing at the feat uses the id the feat received

### Requirement: Content Declared by the Sheet

Every content file MUST be named after a content type the sheet identified by
`schema_id` declares, and every property an entry carries (other than `_id`
and `_source`) MUST be declared by that content type. When a pack adds a
property, the same change MUST add its declaration to the sheet. When the
`schema_id` sheet is in this repository, `scripts/build_index.py` MUST fail on
a content file whose type the sheet does not declare, and on an entry property
the content type does not declare. When the sheet is not in this repository,
the build MUST NOT fail on these checks.

#### Scenario: Undeclared property

- **WHEN** entries in `class.json` carry `stamina_per_level` but the sheet's `class` content type does not declare it
- **THEN** the build fails, naming the pack, the content type and the property, instead of Grimoire silently dropping it on load

#### Scenario: Content type the sheet lacks

- **WHEN** a pack holds `starship.json` but its sheet declares no `starship` content type
- **THEN** the build fails, naming the file and the sheet

### Requirement: Single Source Under a Single Licence

Everything in a pack MUST be covered by the licence it names. A pack drawn from
a licensed publication SHOULD take one book only, and MUST leave out anything
that book references from content under a different licence. A pack carrying
licensed content MUST set `license`, `license_url` and `attribution`, and
`attribution` MUST reproduce the licence's required wording character for
character, with its source recorded in the pack README. Inclusion MUST be
checked against the source's own record of book and licence (or the source
document), not against memory. A pack MUST NOT include artwork, page scans or
logos.

#### Scenario: Item from another book

- **WHEN** the upstream data marks an item referenced by a Player Core class as coming from an OGL book
- **THEN** the converter leaves the item out of the ORC pack

#### Scenario: Licence without attribution

- **WHEN** `_meta.json` sets `license` but not `attribution`
- **THEN** schema validation fails the build

### Requirement: Rules Text Only Under Reserved Material

When a pack's licence reserves setting material (as Paizo's ORC licence reserves
deities, places, planes and organisations), the pack MUST carry rules text only.
The converter MUST drop entries named after reserved material, and MUST drop
list items, table rows and sections naming it. A sentence naming it MUST be
dropped too, unless it states a rule: then only the phrase naming the setting
(an example in brackets, a "such as" tail, the last item of a list) MUST be
taken out. When the phrase scopes the rule and cannot go without changing it,
the whole entry MUST be left out and listed in the pack README. The converter
SHOULD replace
colour-text descriptions with a summary of what the entry grants. When trimming
lead-in colour text, a converter MUST stop at the first sentence that states a
rule, so that no rule is cut. The reserved-material list MUST be specific to the
setting the source belongs to.

#### Scenario: Feat named after the setting

- **WHEN** an upstream feat's name contains a reserved place name
- **THEN** the feat is not in the pack

#### Scenario: Rule shares a sentence with colour

- **WHEN** a feat's first sentence is colour text and its second states the action cost
- **THEN** the first sentence is trimmed and the second is kept

#### Scenario: Rule names the setting in passing

- **WHEN** a feat's rule sentence ends "such as Oras Lore or Green Faith Lore"
- **THEN** the "such as" phrase is taken out and the rule is kept

#### Scenario: Rule scoped by the setting

- **WHEN** a feat's rule grants a bonus only "about Verces"
- **THEN** the feat is left out and listed in the pack README, rather than shipped with a wider rule

### Requirement: Committed, Reproducible Converters

A pack generated from another dataset MUST keep its converter under
`scripts/<upstream>/` so the pack can be regenerated. A converter MUST use only
the Python standard library (a helper in another language MAY extract the
upstream data where the upstream is in that language, as
`scripts/forgesteel/dump.ts` does). A converter MUST read a local checkout or
export whose path it takes as an argument, and MUST NOT fetch over the network.
It MUST rewrite each content file in full - no incremental merges - with
deterministic ordering and UTF-8 output (no ASCII escaping), and SHOULD print
per-type entry counts. Running it twice on the same input MUST produce
byte-identical files. The pack README MUST give the commands that obtain the
upstream input and run the converter.

#### Scenario: Regeneration is stable

- **WHEN** a maintainer runs `python3 scripts/foundry-pf2e/import_pf2e.py /path/to/pf2e` twice against the same checkout
- **THEN** the second run leaves `git status` clean

### Requirement: Upstream Markup Converted to Plain Text

A converter MUST turn upstream markup into plain text: HTML becomes paragraphs
separated by blank lines, upstream inline macros are rendered as readable text
(for Foundry, `@Damage[6d6[fire]]` → "6d6 fire", `@Check[reflex|dc:20|basic]`
→ "DC 20 basic Reflex"), and links to the upstream tool's own pages are
dropped.

#### Scenario: Foundry damage macro

- **WHEN** a spell description contains `@Damage[2d6[fire]]`
- **THEN** the pack entry reads "2d6 fire"

### Requirement: Pack Updates

Every change to a published pack's files MUST raise its `version` and rebuild
the index. Removing an entry MAY happen (characters show the pick as not
installed); changing an id MUST NOT.

#### Scenario: Errata

- **WHEN** a converter fix changes the text of fifty spells
- **THEN** the pack's `version` is raised and the index rebuilt, and characters see the corrected text at once because they reference entries

### Requirement: Build Validation and Publication

`python3 scripts/build_index.py` MUST, for every pack: require `_meta.json`,
validate it against the schema, check `pack_id` against the directory, require
each content file to be an array of objects with a non-empty `_id`, enforce
"Unique Permanent Ids" and "Content Declared by the Sheet", and write
`content-packs/index.json` with each file's `sha256` and byte size. The index
MUST be committed with the pack, and CI MUST fail when it is stale
(`build_index.py --check`).

#### Scenario: Index digest stale

- **WHEN** a PR regenerates `spell.json` without re-running `build_index.py`
- **THEN** the `validate` job fails

### Requirement: Error Handling Standards

Converters and `scripts/build_index.py` are command-line scripts, so an error
is a line on standard error and a non-zero exit:

- Every error MUST name the file, entry or setting it concerns and say what is
  wrong with it.
- A converter MUST stop at an input it cannot read, rather than skip it and
  write a pack with entries silently missing.
- `build_index.py` MUST report every problem it finds in one run, each on its
  own line prefixed with the file it concerns, before exiting non-zero.
- An error MUST NOT be swallowed. An input a script leaves out on purpose (an
  item from another book, say) MUST be left out by a documented rule, not by
  catching an error.

#### Scenario: Malformed upstream file

- **WHEN** a converter meets an upstream JSON file it cannot parse
- **THEN** it stops with an error naming the file and the parse failure, rather than skipping the file and writing a pack with entries silently missing

#### Scenario: Build reports every problem

- **WHEN** a content file defines an id twice and an entry has an undeclared property
- **THEN** `build_index.py` reports both, each prefixed with the file it concerns, and exits non-zero
