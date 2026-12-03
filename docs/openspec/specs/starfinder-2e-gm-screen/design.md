# Design: Starfinder 2E GM Screen Preset

## Context

[SPEC-0006](spec.md) adds `starfinder-2e`, a GM screen preset, as
[ADR-0002](../../../adrs/ADR-0002-starfinder-2e-gm-screen-preset.md) decided:

- one character board, with the conditions generated from Foundry's ORC data;
- the rest of the board written by hand;
- no random tables.

The upstream presets (Daggerheart, Draw Steel, D&D 5e 2014) are hand-written
JSON. None of them is generated, and there is no Pathfinder 2E preset to
adapt.

These facts constrain the design:

- **The preset id must be `starfinder-2e`.** Grimoire's
  `test_bundled_gm_screens.py` reads a preset's party stats against
  `character-sheets/<preset id>/<preset id>.json`.
- **Reference panels are limited.** A `reference` panel holds 30 sections, of
  8,000 characters each and 60,000 in all. A party panel holds 12 stats, and a
  stat's `max` is a sheet value name or an integer from 1 to 30.
- **Credits are limited.** The schema caps `attribution` at 1,000 characters.
  *Pathfinder Player Core*'s ORC attribution, with its author list, is about
  1,200 characters on its own (`content-packs/pf2e-player-core/_meta.json`).
- **Foundry's condition data** at commit
  `6b1bc5fd06080261a9ace4ab31307a9173a65f33` holds:
  - 43 items in `packs/pf2e/conditions/`: 42 from *Pathfinder Player Core*
    and Cursebound from *Pathfinder Player Core 2*;
  - Glitching, Suppressed and Untethered in `packs/sf2e/conditions/`, from
    *Starfinder Player Core*.

  All are ORC and remastered.
- **The text is short once cleaned.** Run through the converter's `text()`,
  the 45 kept conditions come to about 22,500 characters; the longest,
  Unconscious, is about 1,850. Only the 30-section limit binds.
- **One description is a pointer.** Sickened's description is only
  `@Localize[PF2E.condition.sickened.rules]`, which `text()` turns into an
  empty string. The text lives in `static/lang/en.json`, and Foundry's
  `static/lang/sf2e-overrides-en.json` replaces it with Starfinder's wording
  (serums in place of elixirs and potions).
- **No denylist matches today.** Neither the `pf2e` nor the `sf2e` denylist
  matches any condition's text at the pinned commit.

## Goals / Non-Goals

### Goals

- A Starfinder GM applies one preset and has the party's numbers, turn order
  and every Starfinder condition at hand.
- The conditions text is the published ORC wording, chosen and cleaned by code,
  and reproducible at a pinned commit.
- The hand-written panels stay readable JSON that a person can tune, and the
  generator never overwrites them.
- Grimoire's contract tests pass unchanged, and this fork's tests check the
  preset without adding CI runs.

### Non-Goals

- A starship-combat board (`starfinder-2e-starship`).
- Random tables, or rules reference beyond conditions (DCs by level, actions,
  cover).
- A Pathfinder 2E preset.
- Changing the pack converter's behaviour, Grimoire, or the upstream presets.
- Running the generator in CI. CI has no Foundry checkout, and the committed
  preset is what gets checked.

## Decisions

### Conditions from both Player Cores, Cursebound left out

**Choice**: The conditions panels take the ORC conditions of:

- *Starfinder Player Core*, from `packs/sf2e/conditions/`;
- *Pathfinder Player Core*, from `packs/pf2e/conditions/`.

Starfinder's item wins on a name clash. That gives 45 conditions.

**Rationale**: Starfinder Player Core uses the shared conditions, but Foundry
records them under *Pathfinder Player Core*, where they were first printed.
Leaving them out would leave the GM without Off-Guard or Frightened.
Cursebound comes from *Player Core 2* and is gained only by the Pathfinder
oracle, so no Starfinder character can have it. Leaving it out also keeps the
credit to the two books ADR-0002 names.

**Alternatives considered**:
- All 46, Cursebound included: the credits would name a third book, for a
  condition no Starfinder character can gain.
- Starfinder's three only: useless at the table without the shared conditions.

### Two panels split alphabetically

**Choice**: Sort the conditions by name and split them into halves (23 and
22). Each panel's title is generated from the first letters of its first and
last condition ("Conditions B–H", "Conditions I–W").

**Rationale**: A GM looks a condition up by its name, so alphabetical order
is the quickest to search. The split is mechanical, so a condition Foundry adds
later falls into place with no judgement needed. The titles say exactly what
each panel covers.

**Alternatives considered**:
- Foundry's `group` field (death, senses, detection, attitudes): the ungrouped
  and ability conditions plus death come to 31, over the limit. Splitting by
  group also forces a mixed "everything else" panel, and the GM has to know
  which group a condition is in.
- Three or more panels: more board space for no gain, since two hold 60.

### A separate generator beside the converter

**Choice**: `scripts/foundry-pf2e/gm_screen.py` imports `text()` and
`reserved()` from `import_pf2e.py`. It rewrites only the conditions panels of
the committed preset.

**Rationale**: The conditions text is cleaned exactly as the packs' text is, by
the same function, so a fix to `text()` reaches both. The pack converter's
command line, `SYSTEMS` table and one-book-per-pack rule stay as they are,
because the preset's two-book rule lives in its own script. ADR-0002 allowed
either place.

**Alternatives considered**:
- A `--gm-screen` mode of `import_pf2e.py`: one entry point, but a second kind
  of output in a 600-line script, and its `--book` and `--system` flags would
  mean nothing in that mode.
- Copying the cleaning into the new script: the two copies would drift.

### The generator owns panels by title prefix

**Choice**: The generator rewrites the `reference` panels whose titles begin
with `Conditions`. It changes their `title` and `config.sections` only, and
fails unless there are exactly two of them.

**Rationale**: The board's layout is hand-written. The generator therefore
keeps each conditions panel's position and size and touches nothing else, so
moving a panel by hand survives regeneration. The title prefix survives the
generated part of the title (the letters) changing. Requiring exactly two
catches a hand edit that renamed or deleted a panel, rather than writing
conditions somewhere unexpected.

**Alternatives considered**:
- Generating the whole preset from a template inside the script: the board
  would no longer be editable as JSON, and any layout change would need a
  code change.
- Identifying panels by index: silently wrong after panels are reordered.

### Localised text, Starfinder first

**Choice**: Before cleaning, replace each `@Localize[key]` with the value from
`sf2e-overrides-en.json` if that file has the key, and from `en.json`
otherwise. Fail on a key in neither file.

**Rationale**: Sickened has no text without this step. Foundry ships its
Starfinder wording as overrides, and a Starfinder GM should read "serums".
Failing on a missing key is better than writing an empty section.

### Both denylists

**Choice**: Apply both the `sf2e` and `pf2e` Reserved Material denylists to
the conditions' names and text.

**Rationale**: The text comes from both books, so either setting's Reserved
Material could appear in it. Neither matches today, so this costs nothing at
the pinned commit and guards later ones.

### Short attribution in the preset, full credits in a README

**Choice**: The `attribution` holds the ORC Notice, both books with their
copyright lines, the Reserved Material statement and the Foundry credit, all
within 1,000 characters. `gm-screens/starfinder-2e/README.md` holds both
books' full ORC attribution, with their designers and authors, plus the
pinned commit and the regeneration command.

**Rationale**: The schema caps `attribution` at 1,000 characters, and one
book's full attribution is over that. Grimoire shows the attribution in the
catalogue, so it names the licence and the books. The README is where the full
credit and the provenance live, as the packs' READMEs hold theirs. Grimoire
reads only the JSON, so the README changes nothing it loads.

**Alternatives considered**:
- A "Credits" section in a reference panel: puts licence text on the GM's
  board and takes a section slot.
- Dropping the author lists entirely: weaker than the packs' credit for the
  same books.

### Party stats

**Choice**: Eleven stats:

- HP of max, Temp HP and AC;
- Perception and the three saves;
- Class DC;
- Hero Points as 3 pips and Dying as 4 pips, each matching the sheet field's
  `max`;
- Wounded.

**Rationale**: These are the numbers a GM checks for other characters
mid-fight. Pips with an integer max show how close Dying is to death without
any extra field. Doomed is rare. Spell DC is blank for non-casters, while
Class DC applies to every class. Eleven stats leaves one place free under
Grimoire's 12.

### Tests in the existing pytest step

**Choice**: `scripts/tests/test_starfinder_gm_screen.py` checks the committed
preset, and runs the generator against an invented fixture tree. It runs in
the `validate` job's existing `pytest scripts/tests` step.

**Rationale**: It needs only Python and the repository: no Grimoire, no
Foundry. That means no new CI step or run, which matters on this fork. The
fixture is invented, so no Foundry or Paizo text is copied into tests.
Grimoire's own contract tests already cover loading, the digest and the party
stats.

## Architecture

```mermaid
flowchart LR
    subgraph Foundry["foundryvtt/pf2e @ 6b1bc5f"]
        PF["packs/pf2e/conditions<br/>Pathfinder Player Core, ORC"]
        SF["packs/sf2e/conditions<br/>Starfinder Player Core, ORC"]
        L["static/lang<br/>sf2e-overrides-en.json → en.json"]
    end
    PF --> GEN
    SF --> GEN
    L -->|"@Localize"| GEN
    subgraph Repo["this repository"]
        CONV["import_pf2e.py<br/>text(), reserved()"] -->|imported| GEN["gm_screen.py<br/>filter → localise → clean →<br/>sort → split in two"]
        DENY["reserved/pf2e.txt<br/>reserved/sf2e.txt"] --> GEN
        GEN -->|"rewrites title + sections<br/>of 'Conditions…' panels only"| P["gm-screens/starfinder-2e/<br/>starfinder-2e.json"]
        HAND["hand-written:<br/>party, initiative, scratch,<br/>layout, credits"] --> P
        SHEET["character-sheets/starfinder-2e<br/>fields + computed"] -.->|stat names| P
        P --> IDX["build_index.py → gm-screens/index.json"]
        P --> T1["scripts/tests/test_starfinder_gm_screen.py<br/>(validate job)"]
        P --> T2["Grimoire test_bundled_gm_screens.py<br/>(grimoire-contract job)"]
    end
```

The board as a GM sees it:

```mermaid
block-beta
    columns 12
    party["Party: HP, Temp HP, AC, Perception, saves, Class DC, Hero Points, Dying, Wounded"]:12
    init["Initiative<br/>ordered, resets each scene"]:4 c1["Conditions B–H<br/>23 sections"]:4 c2["Conditions I–W<br/>22 sections"]:4
    scratch["Scratch note"]:4 space:8
```

## Risks / Trade-offs

- **Foundry changes a condition** → regenerating at a newer commit rewrites
  the panels. The diff shows every change, as it does for the packs, and the
  README records the commit.
- **The split letters shift** → a condition added near the middle can move the
  split and change both titles. The generator owns the titles, and the tests
  check the split rule, not fixed letters.
- **Hand edits to the conditions panels are lost** → the generator rewrites
  their sections. The README and the script's docstring say the panels are
  generated. Their position and size are kept.
- **Credits split between two places** → the catalogue shows the short
  attribution, and the full one is in the README. Both name both books and the
  ORC Licence.
- **Two books in one artifact** → this departs from the packs' one-book rule.
  The rule for the preset (both Player Cores, nothing else) is stated in
  SPEC-0006 and enforced by code and tests.
- **Markdown rendering** → `text()` writes `|`-separated rows with no header
  separator. Grimoire renders these as plain lines, not tables, which is still
  readable. Few conditions have tables.

## Migration Plan

None. The preset is new. `build_index.py` regenerates `gm-screens/index.json`,
which is committed with it, and the root README gains a row.

## Open Questions

- **Cursebound later?** If a Starfinder book gives a class Cursebound, add
  that book to the generator's sources and to the credits.
- **Starship board.** A `starfinder-2e-starship` preset reading the starship
  sheet is left for its own ADR.

## Clarification Log

1. **Cursebound** → left out. It comes from *Player Core 2* and only the
   Pathfinder oracle gains it.
2. **Panel split** → alphabetical halves, with titles generated from the first
   letters, not Foundry's groups.
3. **Party stats** → the eleven core stats: HP, Temp HP, AC, Perception, the
   saves, Class DC, Hero Points, Dying and Wounded. No Doomed, and no Spell DC.
4. **Generator** → a separate `gm_screen.py` that imports the converter's
   cleaning; the converter is unchanged.
5. **Graph edges** → `implements: [ADR-0002]` and `requires: [SPEC-0003]`, as
   ADR-0002's "Governs" note set out. SPEC-0002 is cited in prose only. The
   qmd search found ADR-0002 alone.
6. **Credits** → found while drafting: the 1,000-character `attribution` limit
   can't hold one book's full ORC attribution. The short form goes in the
   preset and the full credits in a README beside it.
