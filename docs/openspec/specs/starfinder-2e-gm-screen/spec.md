---
status: draft
date: 2026-12-03
implements: [ADR-0002]
requires: [SPEC-0003]
---

# SPEC-0006: Starfinder 2E GM Screen Preset

## Graph Edges

- **Implements:** [ADR-0002](../../../adrs/ADR-0002-starfinder-2e-gm-screen-preset.md): a Starfinder 2E preset whose rules reference is generated from Foundry's Starfinder GM Screen journal
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md). Two dependencies:
  - the party panel reads the `starfinder-2e` sheet's fields and computed values;
  - the generator reuses SPEC-0003's Foundry converter.

## Overview

Adds `starfinder-2e`, a GM screen preset for Grimoire's GM screen, as [ADR-0002](../../../adrs/ADR-0002-starfinder-2e-gm-screen-preset.md) decided. A GM running a Starfinder 2E campaign applies it from **GM screen → Board → Community presets** and gets:

- the party's key numbers, read from the `starfinder-2e` character sheet;
- an initiative tracker;
- a condition summary table, in two side-by-side panels with nothing to click;
- the rest of a GM screen's rules at a glance:
  - checks and DCs, dying and recovery, and building encounters, in untabbed panels;
  - combat, senses and exploration, skills and downtime, Starfinder's own rules and the subsystems, in themed tabbed panels;
- a scratch note.

The board's layout, party panel, initiative and scratch note are written by hand.

The reference panels are written by a generator that reads the Starfinder GM Screen journal in Foundry VTT's `pf2e` system data. It reads it at the commit the Starfinder packs were built from. It reuses the Foundry converter's text cleaning and Reserved Material denylists:
- SPEC-0003 "One Foundry Converter for Both Systems" and "Starfinder Rules Text Only";
- SPEC-0002 for the pipeline those follow.

The journal records no book or licence for its pages, so the generator takes only the pages in a list that names each page's book. The repository owner checks that list against the books.

The preset format is described in [`gm-screens/README.md`](../../../../gm-screens/README.md).

Out of scope:
- a starship-combat board;
- random tables;
- the journal's variant rules;
- a Pathfinder 2E preset;
- any change to Grimoire, its reference panel styling included, or to the upstream presets.

## Requirements

### Requirement: Preset Identity

The preset MUST be published as `gm-screens/starfinder-2e/starfinder-2e.json` and MUST validate against `schema/gm-screen.schema.json`, with:

- `format: grimoire://gm-screen/v1`;
- `id: starfinder-2e`;
- `version` in semver form (`1.0.0` for the first release);
- `author: jonstump`;
- `name` and `system` both `Starfinder 2e`, matching the `starfinder-2e` sheet's own;
- `grimoire_min_version: 1.11.0`, the version that introduced GM screen presets;
- a `description` of at most 1,000 characters that names what the board holds: the party stats, the initiative tracker, the conditions summary, the reference topics and the scratch note;
- `license: ORC` and `license_url: https://paizo.com/orclicense`.

The `id` MUST be `starfinder-2e`, because Grimoire's contract test reads the party panel's stats against `character-sheets/<preset id>/<preset id>.json`.

#### Scenario: Applying the preset

- **WHEN** a GM of a campaign opens **GM screen → Board → Community presets**
- **THEN** "Starfinder 2e" is listed, and applying it replaces that campaign's board with the preset's panels and changes nothing else

#### Scenario: Contract test finds the sheet

- **WHEN** Grimoire's `test_bundled_gm_screens.py` checks the preset's party stats
- **THEN** it reads `character-sheets/starfinder-2e/starfinder-2e.json` and finds every stat there

### Requirement: Credits

The `attribution` MUST be at most 1,000 characters, the schema's limit. It MUST:
- contain the ORC Notice;
- name, as the Licensed Material, every book the page list ("Pages From the GM Screen Journal") names, each with its copyright year and Paizo Inc.;
- state that Pathfinder, Starfinder and their trademarks are Paizo Inc.'s Reserved Material, and that the preset is not published, endorsed or specifically approved by Paizo Inc.;
- credit Foundry VTT's `pf2e` system as the source of the reference text.

`gm-screens/starfinder-2e/README.md` MUST carry:
- each named book's full attribution, as its ORC Notice gives it, designers and authors included;
- the Foundry commit the panels were generated at;
- the command that regenerates them;
- the page list, with each page's book;
- the journal pages left out, and why.

#### Scenario: Attribution within the schema limit

- **WHEN** `scripts/build_index.py --check` validates the preset
- **THEN** the attribution passes the 1,000-character limit and names every book in the page list

#### Scenario: Full credits

- **WHEN** a reader opens `gm-screens/starfinder-2e/README.md`
- **THEN** it gives every named book's full ORC attribution, the Foundry commit, the regeneration command and the page list with books

### Requirement: Board Layout

The preset MUST hold exactly these thirteen panels, in this order, on Grimoire's twelve-column grid. The layout follows a board tuned in play: the party and initiative side by side at the top, with checks and DCs and the scratch note under the party where a GM looks most:

| # | `kind` | `title` | `x` | `y` | `w` | `h` |
|---|--------|---------|-----|-----|-----|-----|
| 1 | `party` | Party | 0 | 0 | 8 | 7 |
| 2 | `initiative` | Initiative | 8 | 0 | 4 | 17 |
| 3 | `reference` | Checks and DCs | 0 | 7 | 4 | 10 |
| 4 | `scratch` | Scratch note | 4 | 7 | 4 | 10 |
| 5 | `reference` | Combat | 0 | 17 | 4 | 12 |
| 6 | `reference` | Conditions (first half, generated title) | 4 | 17 | 4 | 12 |
| 7 | `reference` | Conditions (second half, generated title) | 8 | 17 | 4 | 12 |
| 8 | `reference` | Dying and Recovery | 0 | 29 | 4 | 10 |
| 9 | `reference` | Starfinder | 4 | 29 | 4 | 10 |
| 10 | `reference` | Skills and Downtime | 8 | 29 | 4 | 19 |
| 11 | `reference` | Subsystems | 0 | 39 | 4 | 12 |
| 12 | `reference` | Senses and Exploration | 4 | 39 | 4 | 8 |
| 13 | `reference` | Building Encounters | 0 | 51 | 4 | 10 |

Every panel MUST satisfy `x + w ≤ 12`, and no two panels may overlap. The preset MUST NOT contain `table`, `counter`, `clocks`, `pools` or `note` panels:
- Starfinder 2E has no table-wide resource counter;
- random tables are left for a later version (ADR-0002).

#### Scenario: Loads as laid out

- **WHEN** Grimoire's contract test loads the preset as a board
- **THEN** all thirteen panels load with the positions above, and none is moved or dropped

### Requirement: Party Panel

The `party` panel MUST have `include_inactive: false` and exactly these eleven `stats`, in this order:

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

Every `value`, and every `max` that is a name, MUST be a field or computed value of `character-sheets/starfinder-2e/starfinder-2e.json`. A numeric `max` MUST equal the `max` of that field on the sheet.

#### Scenario: A renamed sheet field

- **WHEN** a change renames the sheet's `hp_temp` field without updating the preset
- **THEN** Grimoire's contract test fails in the `grimoire-contract` CI job, naming the stat

#### Scenario: Dying shown against its limit

- **WHEN** a character's `dying` value is 2
- **THEN** the party panel shows two of four pips filled

### Requirement: Initiative and Scratch Panels

The `initiative` panel MUST have `mode: ordered` and `resets: scene`, because Starfinder 2E creatures act in order of their initiative rolls. The `scratch` panel MUST carry no `config` or `state`.

#### Scenario: Ending a scene

- **WHEN** the GM presses **End scene**
- **THEN** the initiative tracker clears, and the party, reference and scratch panels are unchanged

### Requirement: Pages From the GM Screen Journal

The reference panels MUST be generated from the pages of `packs/sf2e/journals/gm-screen.json` in Foundry's `pf2e` system data at the pinned commit (`6b1bc5fd06080261a9ace4ab31307a9173a65f33`).

The generator MUST hold a **page list**. Each entry names a journal page, by its `name`, together with the book its text comes from and the panel it goes to. Rules for the list:
- Every book it names MUST be published under the ORC License.
- Each entry's book MUST be checked by the repository owner against that book before the list is merged. The PR that adds or changes an entry MUST say that this check was made.
- The generator MUST take only listed pages.
- It MUST report every journal page it skips, by name.
- A listed page missing from the journal MUST stop it with an error.

At the pinned commit the list MUST hold these 45 pages, in this panel order:

| Panel | Pages, in section order |
|-------|-------------------------|
| Conditions (both halves) | Conditions |
| Checks and DCs | Simple DCs, DCs by Level, DC Adjustments, Creature Identification |
| Dying and Recovery | Death, Dying and Unconscious; Hero Points; Treat Wounds |
| Building Encounters | XP Awards, Encounter Budget, Monster Adjustments |
| Combat | Basic Actions, Bonuses and Penalties, Terrain and Cover, Size and Reach, Falling, Counteracting, Special Battles, Summon Trait, Traits |
| Senses and Exploration | Light, Senses, Detecting Creatures, Detecting and Stealth with Other Senses, Exploration Activities, Travel Speed, Resting, Weather Effects, Environmental Damage, Structures and Force Open DCs |
| Skills and Downtime | Skill Actions, Bulk and Encumbered, Earn Income Tasks, Downtime Events, Cost of Living, Treasure, Improving Equipment |
| Starfinder | Hacking, Cinematic Starship Scenes |
| Subsystems | Victory Points, Influence, Attitudes, Research, Chases, Infiltration |

Each entry MUST name the book below. The owner checked these books against their copies. Where a page's rules appear in two books, the book named is the one that holds the rules, and the other is given in brackets for reference only. Page numbers are the printed ones.

| Page | Book | Pages |
|------|------|-------|
| Conditions | *Starfinder Player Core* | 435–441 |
| Simple DCs | *Starfinder GM Core* | 52–53 (also *Player Core* 184) |
| DCs by Level | *Starfinder GM Core* | 52–53 |
| DC Adjustments | *Starfinder GM Core* | 52–53 |
| Creature Identification | *Starfinder GM Core* | 53–54 (also *Player Core* 189–190) |
| Death, Dying and Unconscious | *Starfinder Player Core* | 402–404, 436–437 |
| Hero Points | *Starfinder Player Core* | 404–405 (also *GM Core* 57) |
| Treat Wounds | *Starfinder Player Core* | 201–203 |
| XP Awards | *Starfinder GM Core* | 56–57 |
| Encounter Budget | *Starfinder GM Core* | 74–75 |
| Monster Adjustments | *Starfinder Alien Core* | 7–8, 204–206 |
| Basic Actions | *Starfinder Player Core* | 408–410 |
| Bonuses and Penalties | *Starfinder Player Core* | 391–392 |
| Terrain and Cover | *Starfinder Player Core* | 415–417 |
| Size and Reach | *Starfinder Player Core* | 413 |
| Falling | *Starfinder Player Core* | 410, 413 |
| Counteracting | *Starfinder Player Core* | 421–423 |
| Special Battles | *Starfinder Player Core* | 428 (also *GM Core* 30–32) |
| Summon Trait | *Starfinder Player Core* | 299, 369 |
| Traits | *Starfinder Player Core* | 298–300 |
| Light | *Starfinder Player Core* | 424 |
| Senses | *Starfinder Player Core* | 424–425 |
| Detecting Creatures | *Starfinder Player Core* | 424–426 |
| Detecting and Stealth with Other Senses | *Starfinder Player Core* | 424–425 |
| Exploration Activities | *Starfinder Player Core* | 429–431 |
| Travel Speed | *Starfinder Player Core* | 430 (also *GM Core* 36) |
| Resting | *Starfinder Player Core* | 431 (also *GM Core* 43–44) |
| Weather Effects | *Starfinder GM Core* | 97–99 |
| Environmental Damage | *Starfinder GM Core* | 92, 98–100 |
| Structures and Force Open DCs | *Starfinder GM Core* | 95, 98 |
| Skill Actions | *Starfinder Player Core* | 184–186 |
| Bulk and Encumbered | *Starfinder Player Core* | 234–235, 436 |
| Earn Income Tasks | *Starfinder Player Core* | 185–187 |
| Downtime Events | *Starfinder GM Core* | 46–47 |
| Cost of Living | *Starfinder GM Core* | 49–50 (also *Player Core* 243) |
| Treasure | *Starfinder GM Core* | 58–59 |
| Improving Equipment | *Starfinder Player Core* | 236–237, 268–269 |
| Hacking | *Starfinder GM Core* | 221–224 (also *Player Core* 194–195) |
| Cinematic Starship Scenes | *Starfinder GM Core* | 225–231 |
| Victory Points | *Starfinder GM Core* | 205–207 |
| Influence | *Starfinder GM Core* | 208–211 |
| Attitudes | *Starfinder Player Core* | 199, 435–441 (also *GM Core* 31) |
| Research | *Starfinder GM Core* | 211–213 |
| Chases | *Starfinder GM Core* | 213–216 |
| Infiltration | *Starfinder GM Core* | 217–220 |

The books named are therefore *Starfinder Player Core* (25 pages), *Starfinder GM Core* (19) and *Starfinder Alien Core* (1). No Pathfinder book is named.

These 13 pages MUST be left out:
- the journal's index pages: GM Screen, Playing the Game, Running the Game, Subsystems and Variant Rules, Player Screen;
- its variant rules: Automatic Bonus Progression, Free Archetype, Gradual Attribute Boosts, Proficiency without Level, Ancestry Paragon, Skill Paragon, Level 0 Characters, Galactic Hero Points.

Both the `sf2e` and the `pf2e` Reserved Material denylists in `scripts/foundry-pf2e/reserved/` MUST be applied, as SPEC-0003 "Starfinder Rules Text Only" applies them to the packs. A list item or table row that matches either MUST be dropped, and a sentence that matches MUST be dropped or lose the phrase naming the setting, as the converter's `Reserved.scrub()` does for the packs. A rule sentence the setting scopes MUST stop the run with an error naming it, so a person decides. A page's source citation ("*Source: Starfinder Player Core pg. 405*") is not rules text: it MUST be kept, though it names the game.

#### Scenario: A rule sentence scoped by the setting

- **WHEN** a listed page's rule sentence cannot keep its meaning without a reserved term
- **THEN** the generator exits non-zero naming the sentence, and writes nothing

#### Scenario: Only listed pages

- **WHEN** the generator runs at the pinned commit
- **THEN** it writes sections for the 45 listed pages, and reports the 13 others as skipped

#### Scenario: A page Foundry adds later

- **WHEN** a later commit adds a page "Vehicle Combat" that is not in the list
- **THEN** no section is written for it, and the run reports it as skipped

#### Scenario: A listed page is renamed

- **WHEN** a later commit renames "Simple DCs" so that no page has that name
- **THEN** the generator exits non-zero naming "Simple DCs", and writes nothing

#### Scenario: A Reserved Material row

- **WHEN** a table row in a listed page names a setting term on either denylist
- **THEN** that row is absent from the section

### Requirement: Page Text

Each page's text MUST be produced from its `text.content` HTML. The result MUST contain no HTML tag and no `@` macro. The steps:

1. **Localisation.** Every `@Localize[key]` MUST be replaced by the value of `key`. That value comes from Foundry's `static/lang/sf2e-overrides-en.json` when that file has it, and from `static/lang/en.json` otherwise. A label in braces after the macro wins.
2. **Embeds.** Every `@Embed[...]` MUST be replaced by its label in braces when given, and otherwise removed. The embedded items are not read: at the pinned commit most of them are not in `packs/sf2e/actions`, so their books can't be checked, and the heading above each embed already names the action.
3. **Journal markup.** Before cleaning:
   - each heading becomes a `####` Markdown heading;
   - bold text becomes `**bold**`;
   - an action icon (`<span class="pf2-icon">`) becomes the converter's action text, such as `[one action]`;
   - a superscript note marker becomes `(x)`;
   - the page's closing footer (its section, and its source floated right) becomes one line, `*Source: <book> pg. <pages>*`.
4. **Tables.** Every HTML `<table>` MUST be converted before cleaning:
   - **one column**: each cell becomes a paragraph, since the journal uses these to box prose;
   - **otherwise** a GFM Markdown table:
     - the first row is the header when all its cells are header cells, and the header is otherwise left empty;
     - every cell is cleaned by `text()`, with its paragraphs joined by `; ` (or a space after a full stop) and `|` written as `\|`;
     - a cell with `colspan` is repeated across the columns it spans, and a cell with `rowspan` is repeated in the rows it spans;
     - short rows are padded with empty cells;
   - a row whose one cell spans the whole table (a footnote) becomes a paragraph after the table;
   - a `<caption>` becomes a bold line before it.
5. **Cleaning.** Everything else MUST go through the Foundry converter's own `text()` cleaning. That cleaning turns `@UUID`, `@Check`, `@Damage` and the rest of Foundry's HTML into plain paragraphs and lists, as it does for the packs. A line that then opens with `* ` is escaped as `\* `, so a footnote doesn't read as a list.
6. **First column on one line.** Grimoire sizes a table's columns to fit, so a long rules column squeezes the first column down to its longest word. After cleaning, the first cell of every Markdown table row, the conditions summary tables included, MUST have its spaces written as non-breaking spaces (U+00A0) and a word joiner (U+2060) after each hyphen, so a name such as `Persistent Damage` or `Off-Guard` stays on one line. A first cell over 40 characters is left as it is, so it can still wrap.

A page whose cleaned text is empty MUST stop the generator with an error naming it.

#### Scenario: Sickened in Starfinder's wording

- **WHEN** the generator reads the Conditions page row for Sickened, whose rules cell is `@Localize[PF2E.condition.sickened.rules]`
- **THEN** its row holds the text from `sf2e-overrides-en.json`, which names serums, not elixirs and potions

#### Scenario: A table becomes a Markdown table

- **WHEN** the generator reads DCs by Level
- **THEN** the section holds a GFM table with a header row and a separator row, which Grimoire draws as a table

#### Scenario: A merged cell

- **WHEN** a table cell has `colspan="2"`
- **THEN** its text appears in both columns of that row, and every row of the Markdown table has the same number of cells

#### Scenario: A row pointing at another condition's rules

- **WHEN** the generator reads the Conditions row for Dazzled, whose rules cell is `@Localize[PF2E.condition.concealed.rules]`
- **THEN** its row holds Dazzled's own rules, and the run prints that it corrected Dazzled

#### Scenario: A one-column table

- **WHEN** the generator reads Hero Points, whose table has one column of boxed prose
- **THEN** the section holds those cells as paragraphs, not as a Markdown table

#### Scenario: A name kept on one line

- **WHEN** the generator writes the Conditions G–U row for Persistent Damage
- **THEN** its first cell is `Persistent` and `Damage` joined by a non-breaking space, so Grimoire gives the column room for the whole name

#### Scenario: Missing localisation

- **WHEN** a page's `@Localize` key is in neither language file
- **THEN** the generator exits non-zero naming the page and the key, and writes nothing

### Requirement: Conditions Summary Panels

The Conditions page's table MUST be written as two `reference` panels of one section each, in a two-column table `Condition | Rules`:
- one row per row of the journal's table, in its order;
- each condition's name taken from its `@UUID` label;
- each row's rules being that condition's own. At the pinned commit the journal gives Dazzled the rules of concealed. When a row's `@Localize` key names another condition and the row's own key exists, the generator MUST use the row's own and report the correction.

Rows are split alphabetically: the first panel takes the first half, rounded up, and the second takes the rest. Each panel's `title` MUST be `Conditions X–Y`, where X and Y are the first letters of its first and last condition's names, joined by an en dash. Each half MUST repeat the table's header. Its one section MUST be untitled, since Grimoire shows a lone section's title above its text and would repeat the panel's title.

The conditions the journal leaves out of its table appear on the pages that cover them:
- dying, doomed, unconscious and wounded on Death, Dying and Unconscious;
- the detection states on Detecting Creatures;
- the attitudes on Attitudes.

Each half MUST be at most 8,000 characters. A half over that limit MUST stop the generator with an error rather than be cut.

#### Scenario: Split at the pinned commit

- **WHEN** the generator runs against commit `6b1bc5fd06080261a9ace4ab31307a9173a65f33`
- **THEN** panels 3 and 4 each hold one section, a `Condition | Rules` table; together they have the journal's 29 rows, the first panel taking 15 and the second 14

#### Scenario: Starfinder's own conditions

- **WHEN** the generator runs at the pinned commit
- **THEN** Glitching, Suppressed and Untethered each have a row

### Requirement: Reference Panels

Every other listed page MUST go to the panel the page list names, in the list's order:

- **Untabbed panels** (Checks and DCs, Dying and Recovery, Building Encounters) MUST hold exactly one section, untitled so that Grimoire doesn't repeat the panel's title above it. Its text joins the panel's pages in order, each under a `## <page name>` heading. Grimoire shows a one-section panel with no buttons.
- **Tabbed panels** (Combat, Senses and Exploration, Skills and Downtime, Starfinder, Subsystems) MUST hold one section per page, titled with the page's name. Grimoire shows a tab's title only on its button, so each section's text MUST open with a `## <section title>` heading.
- **A page longer than 8,000 characters** MUST be split at its headings into consecutive sections titled `<page name> (1)`, `<page name> (2)` and so on. Each is filled with whole heading blocks up to 8,000 characters, its `##` heading included. A heading block over 8,000 characters is cut between its paragraphs, and a table between its rows, each piece of a table repeating its header. At the pinned commit Traits and Chases need this. A single paragraph over 8,000 characters that is not a table MUST stop the generator with an error.

`##` is used for these page headings because Grimoire draws it larger than the `####` the journal's own headings become, so a page's title reads as the parent of its sub-headings.

Every section MUST carry an `id`: its title (an untitled section's panel title) as a lowercase slug of letters, digits and hyphens, at most 40 characters. Grimoire keeps a section's id only when it is such a token, and makes up a new one otherwise, so without it the board Grimoire loads would differ from the file.

No panel may hold more than 30 sections, or more than 60,000 characters of section text. An untabbed panel's one section MUST be at most 8,000 characters. A panel that would break a limit MUST stop the generator with an error rather than drop or cut text.

#### Scenario: An untabbed panel

- **WHEN** a GM looks at Checks and DCs on the board
- **THEN** it shows the Simple DCs, DCs by Level, DC Adjustments and Creature Identification tables one after another, with no buttons

#### Scenario: A tab names itself

- **WHEN** a GM opens the Hacking tab of the Starfinder panel
- **THEN** its text opens with a `## Hacking` heading, though the journal page opens with a paragraph

#### Scenario: A long page

- **WHEN** the generator writes Chases
- **THEN** the Subsystems panel holds consecutive sections "Chases (1)", "Chases (2)" and so on, each at most 8,000 characters, with no text lost

### Requirement: Generator

The reference panels MUST be written by `scripts/foundry-pf2e/gm_screen.py`. It takes the path to a checkout of `foundryvtt/pf2e` as its argument. It MUST import `text()`, `scrub()` and `reserved()` from `import_pf2e.py` rather than copy them. The pack converter's command line and output MUST NOT change.

The generator MUST:

- read the preset already in `gm-screens/starfinder-2e/starfinder-2e.json`, and rewrite only the `reference` panels it owns:
  - the two whose titles begin with `Conditions`;
  - those titled exactly as the other panels in the page list.

  It rewrites their `title` (for the conditions panels only) and `config.sections`, keeping their position and size;
- leave every other panel and every top-level field exactly as it found them;
- stop with an error, writing nothing, when the preset lacks an owned panel or holds one twice;
- write the JSON with two-space indentation, keys in the order it found them, non-ASCII characters as themselves and a trailing newline. A run with nothing changed in Foundry then leaves the file byte-for-byte the same;
- print the section count for each panel it wrote, and every page it skipped.

The sparse checkout it needs (`packs/sf2e/journals`, `static/lang/en.json` and `static/lang/sf2e-overrides-en.json`) MUST be given in the script's docstring and in the preset README, with the pinned commit.

#### Scenario: Hand-written panels survive a run

- **WHEN** the party panel's stats and a reference panel's position have been edited by hand and the generator runs
- **THEN** both edits are kept, and only the owned panels' sections (and the conditions panels' titles) are rewritten

#### Scenario: Regeneration is stable

- **WHEN** the generator runs twice at the pinned commit
- **THEN** the second run leaves `starfinder-2e.json` byte-for-byte identical

#### Scenario: Pack converter unchanged

- **WHEN** `import_pf2e.py --system sf2e` runs after this change
- **THEN** it accepts the same arguments and writes the same packs as before

### Requirement: Catalogue

The change MUST regenerate and commit `gm-screens/index.json` with `scripts/build_index.py`. The root `README.md` GM screen preset table MUST gain a "Starfinder 2e" row linking `gm-screens/starfinder-2e/` and naming what the board holds, in the style of the existing rows.

#### Scenario: Index is current

- **WHEN** CI runs `scripts/build_index.py --check`
- **THEN** it validates the preset and finds it in `gm-screens/index.json` with a matching digest

### Requirement: Tests

`scripts/tests/test_starfinder_gm_screen.py` MUST check the committed preset for:

- the thirteen panels, positions and party stats this spec lists;
- the two conditions panels: one `Condition | Rules` table each, 29 rows between them, with Glitching, Suppressed and Untethered present;
- each owned panel's sections, in the page list's order;
- no section longer than 8,000 characters, and no panel over 30 sections or 60,000 characters;
- no HTML tag or `@` macro left in any text;
- every Markdown table well formed: a separator row, and the same number of cells in every row.

It MUST also run the generator against a small hand-built Foundry tree under `scripts/tests/fixtures/` and check that it:

- takes only listed pages, reports the others, and fails on a missing listed page;
- prefers `sf2e-overrides-en.json` for `@Localize`;
- converts tables, merged cells included, to Markdown;
- splits an over-long page at its headings;
- rewrites only the owned panels;
- is byte-for-byte stable across two runs.

The fixture MUST hold invented text, never Foundry's own. The tests run in the `validate` job's existing pytest step. This change MUST NOT add a CI job, step or workflow.

Before the PR, the preset MUST be applied to a Starfinder campaign in Grimoire, and its panels read.

#### Scenario: A panel over the limit

- **WHEN** a hand edit puts 31 sections in one reference panel
- **THEN** the test fails, naming the panel

#### Scenario: Generator touches a hand-written panel

- **WHEN** a change to the generator makes it rewrite the scratch panel
- **THEN** the fixture test fails

### Requirement: Error Handling Standards

The generator MUST follow SPEC-0002 "Error Handling Standards", as the Foundry converter does (SPEC-0003). These failures MUST stop it, before it writes the preset:
- a missing checkout or journal file;
- an unreadable or malformed Foundry or preset file;
- a missing localisation key;
- a listed page that is missing or empty;
- a paragraph, untabbed panel or conditions half over 8,000 characters;
- a panel over its limits;
- a preset without exactly one of each owned panel.

Each failure exits non-zero with one line naming the problem and the file, page or panel concerned. No error may be ignored. A page skipped on purpose (not in the list) is reported in the run's output, not silently dropped.

#### Scenario: Wrong checkout

- **WHEN** the generator is run against a checkout without `packs/sf2e/journals/gm-screen.json`
- **THEN** it exits non-zero naming the missing file, and the preset file is unchanged

#### Scenario: Malformed journal

- **WHEN** the journal's JSON fails to parse, or a page has no `name`
- **THEN** the generator exits non-zero naming the file, and the preset file is unchanged
