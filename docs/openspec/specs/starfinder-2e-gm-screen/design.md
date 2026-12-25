# Design: Starfinder 2E GM Screen Preset

## Context

[SPEC-0006](spec.md) adds `starfinder-2e`, a GM screen preset, as [ADR-0002](../../../adrs/ADR-0002-starfinder-2e-gm-screen-preset.md) decided:

- one character board;
- its reference panels generated from Foundry's Starfinder GM Screen journal, through a page list the owner checks;
- the rest of the board written by hand;
- no random tables.

This is a revision. The first design generated the full text of 45 condition items into two tabbed panels (merged generator: PR #38; preset: PR #39, held as a draft). Tried in Grimoire, it was slow to use:
- 45 small buttons, each opening 13px paragraphs;
- far narrower than a GM screen such as the one on Archives of Nethys.

Grimoire's selected-button colour (`var(--accent)` is undefined in its themes) and its font sizes are upstream's. A preset can't change them.

These facts constrain the design:

- **The preset id must be `starfinder-2e`.** Grimoire's `test_bundled_gm_screens.py` reads a preset's party stats against `character-sheets/<preset id>/<preset id>.json`.
- **Grimoire's limits.**
  - A `reference` panel holds 30 sections, at most 8,000 characters each and 60,000 in all.
  - A board holds 60 panels, 12 columns wide and up to 200 rows deep, and a reference panel is at least 4 × 8.
  - A party panel holds 12 stats.
  - Sections render as Markdown with GFM tables. A one-section panel shows no buttons.
- **Credits are limited.** The schema caps `attribution` at 1,000 characters, less than one book's full ORC attribution.
- **Foundry's journal** `packs/sf2e/journals/gm-screen.json`, at commit `6b1bc5fd06080261a9ace4ab31307a9173a65f33`:
  - **Pages.** 58 pages, about 107,500 characters once cleaned:
    - 5 are index pages;
    - 8 are variant rules;
    - the other 45 are kept (SPEC-0006 lists them).
  - **No licence data.** Pages carry no publication or licence fields. The condition items do, but the journal doesn't.
  - **Conditions.** The Conditions page is a 29-row table. Its rules cells are mostly `@Localize[PF2E.condition.<name>.rules]`, Foundry's shorter rules text. Resolved with Starfinder overrides first, it comes to about 13,800 characters, so it needs two sections.
  - **Long pages.** Chases (about 9,200 characters) is the only page over the 8,000-character section limit.
  - **Tables and macros.**
    - Eleven pages have merged table cells (`colspan`/`rowspan`).
    - Three use `@Embed`.
    - The rest use `@UUID`, `@Localize`, `@Check` and `@Damage`, which the converter already handles.
  - **Denylists.** The denylists match only a few words (in Earn Income Tasks and Cinematic Starship Scenes). Scrubbing drops those rows or sentences.
- **Books.** The owner checked each listed page against their copies of the books. The 45 pages come from *Starfinder Player Core* (25), *Starfinder GM Core* (19) and *Starfinder Alien Core* (1, Monster Adjustments: Starfinder has no Monster Core, and GM Core has no elite or weak tables). No page needs a Pathfinder book. SPEC-0006 lists each page's book.

## Goals / Non-Goals

### Goals

- A Starfinder GM applies one preset and has the party's numbers, turn order and a GM screen's rules at hand.
- The most-used tables are readable without a click.
- The text is Foundry's ORC material, chosen by a checked list and cleaned by code, and reproducible at a pinned commit.
- The hand-written panels and the layout stay readable JSON a person can tune, and the generator never overwrites them.
- Grimoire's contract tests pass unchanged, and this fork's tests check the preset without adding CI runs.

### Non-Goals

- A starship-combat board (`starfinder-2e-starship`).
- Random tables.
- The journal's variant rules.
- A Pathfinder 2E preset.
- Changing the pack converter's behaviour, Grimoire (its reference panel styling included) or the upstream presets.
- Running the generator in CI. CI has no Foundry checkout, and the committed preset is what gets checked.

## Decisions

### The journal, not condition items

**Choice**: Generate the reference panels from `packs/sf2e/journals/gm-screen.json`.

**Rationale**: It is Foundry's own Starfinder GM screen: summary tables and short rules, the shape a GM wants mid-session. It covers the topics of the Archives of Nethys screen, at the commit the packs already pin. DCs, XP and treasure tables aren't items, so the item route could never reach them.

**Alternatives considered**:
- Keep condition items and add hand-written tables: the hand-written part is where wording drifts and licence slips get in.
- Scrape the Archives of Nethys screen: not this fork's data pipeline, and nothing in it records licence per section. It was used as a topic checklist only.

### A page list checked by the owner

**Choice**: The generator holds a list mapping each page name to its book and its panel. The owner checks each book against the published book once. Only ORC books may be named. Unlisted pages are skipped and reported, and a listed page that has gone missing is an error.

**Rationale**: The journal can't tell us a page is ORC, so a person has to, once per page. Keeping that judgement in a reviewed list makes it explicit and diffable. A page Foundry adds can't slip in unchecked, and a renamed page fails loudly instead of vanishing. The list also places pages on panels, so the grouping is data, not code paths.

**Alternatives considered**:
- Trust the whole journal as ORC: faster, but nothing shows a given page's source, and the credits couldn't name books with confidence.
- Infer books from text cues: unreliable, and still unchecked.

### Core plus subsystems, variant rules out

**Choice**: Take every page except the 5 index pages and the 8 variant rules.

**Rationale**: The index pages only link to other pages. The variant rules change how a campaign is built, not how a session is run, and a table that uses one adds it by hand. The subsystems (chases, infiltration, influence, research, victory points) are run mid-session and belong on a GM screen.

### Conditions as a two-panel summary table

**Choice**: Write the Conditions page as a `Condition | Rules` table, split alphabetically into two one-section panels: 15 rows and 14 at the pinned commit. Each is titled from its first and last letters.

**Rationale**: A GM scans a table by name and reads the row, with no clicking. The summary text is what Foundry's own GM screen shows. The resolved table is about 13,800 characters, over one section's 8,000, so it takes two panels side by side. The conditions not in the table (dying and doomed, detection states, attitudes) are on the pages that cover them.

**Alternatives considered**:
- Summary plus a full-text panel: brings back the tabs that didn't work.
- Shortening the summaries to fit one section: rewriting rules text, which the fork would then own.

### Key tables open, the rest grouped

**Choice**: Three untabbed panels (Checks and DCs, Dying and Recovery, Building Encounters), each one section joining its pages under `###` headings. Five themed tabbed panels (Combat, Senses and Exploration, Skills and Downtime, Starfinder, Subsystems), one section per page. The layout is a fixed 12-column grid, 61 rows deep, set by hand in the preset.

**Rationale**:
- The open panels hold what a GM checks every session: DCs, dying, encounter budget. Their combined text is small (under 3,500 characters each).
- Themed tabs keep the long tail findable without a board of 45 panels.
- Grimoire draws a one-section panel without buttons, so "open" needs nothing from Grimoire.

**Alternatives considered**:
- Themed tabs everywhere: compact, but the most-used tables need clicks.
- One panel per page: nothing to click, but a long board where the GM scrolls to find anything.

### Tables become Markdown tables

**Choice**: Convert each HTML table to a GFM table before cleaning:
- the first row becomes the header;
- cell text is cleaned and joined to one line, and `|` is escaped;
- merged cells are repeated across what they span.

**Rationale**: Most of the journal is tables, and Grimoire renders GFM tables as tables. The converter's `text()` writes rows as `a | b |` lines with no separator, which Grimoire shows as plain text. Repeating merged cells keeps every row the same width, which GFM needs. The pack converter keeps its own output (SPEC-0003): the new conversion lives in `gm_screen.py`.

### Splitting a long page at its headings

**Choice**: A page over 8,000 characters is split into `<page> (1)`, `<page> (2)` and so on, filled with whole heading blocks. A single block over the limit is an error.

**Rationale**: Only Chases needs it today. Splitting at headings keeps each section readable on its own, and failing on an oversized block beats cutting text.

### A separate generator beside the converter

**Choice**: `scripts/foundry-pf2e/gm_screen.py`, reworked from the condition generator merged in PR #38. It imports `text()` and the `Reserved` class from `import_pf2e.py`, and builds one `Reserved(["pf2e", "sf2e"])` for both games. *(Before the upstream sync in PR 82 it imported `scrub()` and `reserved()`, which upstream replaced with that class.)*

**Rationale**: The text is cleaned by the same functions as the packs, so a fix reaches both. The pack converter's command line and output stay as they are. The existing script's preset handling is reused:
- reading the preset and owning panels by title;
- the stable JSON writing;
- the error handling.

### The generator owns panels by title

**Choice**: It rewrites the two reference panels whose titles begin with `Conditions` (title and sections), and the panels titled exactly as the page list names (sections only). It fails unless each owned panel appears exactly once.

**Rationale**: The layout is hand-written, so position and size are never touched, and moving a panel by hand survives regeneration. The conditions titles are generated (their letters can shift), so they are found by prefix. Every other owned title is fixed. Requiring each exactly once catches a hand edit that renamed or deleted a panel.

### Localised text, Starfinder first

**Choice**: Replace each `@Localize[key]` with the value from `sf2e-overrides-en.json` if present, else `en.json`. Fail on a key in neither.

**Rationale**: The conditions table is mostly localisation keys, and Starfinder's wording (Sickened's serums) lives in the overrides.

### Both denylists

**Choice**: Apply both the `sf2e` and `pf2e` Reserved Material denylists to every section.

**Rationale**: The journal is Starfinder's, but its shared rules come from Pathfinder text, so either setting's terms could appear. They match a few words today, and `Reserved.scrub()` drops those rows, or the phrase naming the setting in a rule sentence. Citation lines are held out of the scrub, since "Starfinder" is itself a reserved term.

### Short attribution in the preset, full credits in a README

**Choice**: The `attribution` holds:
- the ORC Notice;
- every listed book with its copyright line;
- the Reserved Material statement;
- the Foundry credit;

all within 1,000 characters. `gm-screens/starfinder-2e/README.md` holds:
- each book's full ORC attribution;
- the pinned commit and regeneration command;
- the page list with books;
- the pages left out.

**Rationale**: One book's full attribution is over the cap. Grimoire shows the attribution in the catalogue, so it names the licence and the books, and the README is where full credit and provenance live, as for the packs.

### Party stats

**Choice**: Eleven stats:
- HP of max, Temp HP and AC;
- Perception and the three saves;
- Class DC;
- Hero Points as 3 pips and Dying as 4 pips;
- Wounded.

**Rationale**: These are the numbers a GM checks mid-fight. Pips show how close Dying is to death. Doomed is rare. Spell DC is blank for non-casters, while Class DC applies to every class.

### Tests in the existing pytest step

**Choice**: `scripts/tests/test_starfinder_gm_screen.py` checks the committed preset, and runs the generator against an invented fixture tree, in the `validate` job's existing pytest step.

**Rationale**: It needs only Python and the repository, so no new CI run. The fixture is invented, so no Foundry or Paizo text is copied into tests.

## Architecture

```mermaid
flowchart LR
    subgraph Foundry["foundryvtt/pf2e @ 6b1bc5f"]
        J["packs/sf2e/journals/gm-screen.json<br/>58 pages, no licence data"]
        L["static/lang<br/>sf2e-overrides-en.json → en.json"]
    end
    J --> GEN
    L -->|"@Localize"| GEN
    subgraph Repo["this repository"]
        LIST["page list in gm_screen.py<br/>page → book (ORC, owner-checked) → panel"] --> GEN
        CONV["import_pf2e.py<br/>text(), Reserved"] -->|imported| GEN["gm_screen.py<br/>select → localise → embeds →<br/>tables → Markdown → clean →<br/>scrub → split → place"]
        DENY["reserved/pf2e.txt<br/>reserved/sf2e.txt"] --> GEN
        GEN -->|"rewrites sections of owned<br/>reference panels only"| P["gm-screens/starfinder-2e/<br/>starfinder-2e.json"]
        HAND["hand-written:<br/>party, initiative, scratch,<br/>layout, credits"] --> P
        SHEET["character-sheets/starfinder-2e<br/>fields + computed"] -.->|stat names| P
        P --> IDX["build_index.py → gm-screens/index.json"]
        P --> T1["scripts/tests/test_starfinder_gm_screen.py<br/>(validate job)"]
        P --> T2["Grimoire test_bundled_gm_screens.py<br/>(grimoire-contract job)"]
    end
```

The board as a GM sees it. Two panels are taller than one row here: Initiative runs down beside Checks and DCs and the scratch note, and Skills and Downtime runs down beside Subsystems and Senses and Exploration.

```mermaid
block-beta
    columns 12
    party["Party: HP, Temp HP, AC, Perception, saves, Class DC, Hero Points, Dying, Wounded"]:8 init["Initiative<br/>ordered, resets each scene"]:4
    dcs["Checks and DCs<br/>no tabs"]:4 scratch["Scratch note"]:4 space:4
    combat["Combat<br/>9 tabs"]:4 c1["Conditions (first half)<br/>table, no tabs"]:4 c2["Conditions (second half)<br/>table, no tabs"]:4
    dying["Dying and Recovery<br/>no tabs"]:4 sf["Starfinder<br/>Hacking, Starship Scenes"]:4 skills["Skills and Downtime<br/>7 tabs"]:4
    subs["Subsystems<br/>6+ tabs"]:4 senses["Senses and Exploration<br/>10 tabs"]:4 space:4
    enc["Building Encounters<br/>no tabs"]:4 space:8
```

## Risks / Trade-offs

- **ORC rests on a hand check** → a wrong book in the list would mis-credit a page. The list is reviewed in its PR, and the README publishes it so anyone can check it.
- **Foundry changes the journal** → a renamed page fails the run, a new page is reported and skipped, and changed text shows in the regenerate diff.
- **Summaries, not full text** → a GM settling an edge case opens the pack or the book. The summaries are Foundry's, not ours.
- **Tight conditions halves** → each half is about 7,000 characters against the 8,000 limit. If a later commit lengthens the summaries past it, the generator fails rather than cut. The fix then is a third conditions panel and a spec change.
- **Tabs remain on themed panels** → their styling is Grimoire's. The open panels carry the tables used most.
- **Hand edits to owned panels are lost** → the generator rewrites their sections. The README and docstring say so. Positions are kept.
- **More books in one artifact** → the credits must name each. The attribution names them, and the README carries the full text.

## Migration Plan

The preset has not been released (PR #39 is held as a draft), so nothing installed needs migrating. In the repository:

- `scripts/foundry-pf2e/gm_screen.py` (merged in PR #38) is reworked:
  - its condition-item selection is replaced by the journal page list and table conversion;
  - its preset handling, JSON writing and error handling are kept.
- PR #39 is reworked to the thirteen-panel layout, or closed and replaced.
- The epic's stories are re-planned from this revision:
  - #34 (generator) needs a follow-up story for the rework;
  - #35 (preset) and #36 (tests) change scope.
- Each listed page's book is settled (see SPEC-0006). Before the generator story starts, the owner supplies the full credits text of each named book not already in the repository. *Starfinder Player Core* is in `content-packs/*/_meta.json`. The owner has supplied *Starfinder GM Core*'s and *Starfinder Alien Core*'s.

## Open Questions

- **Starship board**: a `starfinder-2e-starship` preset reading the starship sheet is left for its own ADR.

## Clarification Log

1. **Cursebound** (first version) → left out. It is moot now: the journal's conditions table doesn't carry it.
2. **Party stats** → the eleven core stats. No Doomed, and no Spell DC.
3. **Generator** → a separate `gm_screen.py` that imports the converter's cleaning; the converter is unchanged.
4. **Graph edges** → `implements: [ADR-0002]` and `requires: [SPEC-0003]`. SPEC-0002 is cited in prose only.
5. **Credits** → the 1,000-character limit can't hold one book's full attribution, so the short form goes in the preset and the full credits in a README.
6. **(Revision) Pages** → core plus subsystems: every page but the index pages and variant rules.
7. **(Revision) Conditions** → a summary table only, from Foundry's shorter rules text.
8. **(Revision) Licence** → the owner confirms each page's book; the generator keeps the list.
9. **(Revision) Layout** → key tables in untabbed panels, the rest in themed tabbed panels.
10. **(Revision) Grimoire's button colour and font size** → upstream issues, out of this fork's scope.
