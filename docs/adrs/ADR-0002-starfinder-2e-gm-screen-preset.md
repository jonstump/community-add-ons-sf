---
status: proposed
date: 2026-12-03
decision-makers: [jonstump]
---

# ADR-0002: A Starfinder 2E GM screen preset with a rules reference generated from Foundry's Starfinder GM Screen journal

## Context and Problem Statement

Grimoire's GM screen is a board of built-in tools placed on a twelve-column grid:
- counters, clocks and token pools;
- an initiative tracker;
- the party at a glance;
- rules reference panels;
- random tables;
- a scratch note.

A **preset** (`gm-screens/<id>/<id>.json`, see [`gm-screens/README.md`](../../gm-screens/README.md)) sets that board up for one game, so a GM starts from the trackers their system uses. This repository has presets for Daggerheart, Draw Steel and D&D 5e (2014). It has none for Starfinder 2E, and none for Pathfinder 2E to adapt. How should this fork give a Starfinder 2E GM a ready-made board, and where should its rules text come from?

Three constraints shape the answer:

- **The preset's id must be the sheet's id.** Grimoire's contract test (`backend/tests/test_bundled_gm_screens.py`) checks a preset's `party` stats against `character-sheets/<preset id>/<preset id>.json`. It fails a preset whose party stats name a sheet that isn't there. The character board is therefore `starfinder-2e`. A starship board would have to be `starfinder-2e-starship`.
- **Rules text must be ours to share.** The D&D preset quotes the SRD 5.1 under CC-BY-4.0. Starfinder 2E's rules are published under the ORC License. This fork's packs are built from Foundry VTT's `pf2e` system at commit `6b1bc5fd06080261a9ace4ab31307a9173a65f33`. There, every *item* (condition, action, feat) records its book and licence. *Journal* pages record neither.
- **What Grimoire draws is fixed.** A `reference` panel shows its sections as small buttons, one per section, with 13px text under them. A preset can't change that styling.

### What the first version taught

The first version of this decision generated the full text of every condition (45 sections) into two tabbed panels (PR #39). Applied to a campaign, it showed two problems:
- Clicking through 45 tiny buttons to read 13px paragraphs is slow at the table.
- The board covered far less than the GM screen on Archives of Nethys. That screen also carries DCs, actions, cover, detection, encounter building, treasure, hacking and more.

Grimoire's selected-button colour bug (`var(--accent)` is undefined in its themes) is upstream's to fix. It is out of this fork's scope.

Foundry's own Starfinder data has the answer to both. `packs/sf2e/journals/gm-screen.json` holds 58 pages of GM screen material:
- a condition summary table that uses Foundry's shorter condition rules text;
- DC, XP, encounter and treasure tables;
- actions, senses, terrain and the Starfinder subsystems.

## Decision Drivers

* **Useful at the table.** Rules a GM looks up mid-session should be readable at a glance: tables, not stacks of tabs.
* **Rules text that is licensed and accurate.** Wording copied by eye drifts from the book, and text from outside ORC can't be published.
* **Consistent with the packs.** The Starfinder packs come from Foundry at a pinned commit, keep only ORC material and can be regenerated (SPEC-0002, SPEC-0003). The preset's rules text should be held to the same standard.
* **Passes Grimoire's contract test as it stands.** No changes to Grimoire or to upstream presets.
* **Stay inside this fork's scope.** Starfinder 2E only.

## Considered Options

* **A preset whose reference panels are generated from Foundry's Starfinder GM Screen journal.** The pages are chosen and credited through a list the repository owner checks against the books. The rest of the board is written by hand.
* **A preset whose conditions are generated from Foundry's condition items**, as in the first version: per-item licence data, full text, conditions only.
* **A hand-written preset**, with every rule typed or summarised into the JSON by hand.
* **A trackers-only preset** with no rules reference: party, initiative and a scratch note.

## Decision Outcome

Chosen option: **a preset whose reference panels are generated from Foundry's Starfinder GM Screen journal**.
- It is the rules-at-a-glance material a Starfinder GM screen carries, already shaped for that use: summary tables rather than full entries.
- It comes from the same source and commit as the packs.
- It can be regenerated and checked.

The journal records no book or licence, so a checked page list stands in for the per-item data.

Its shape:

- **One board, `gm-screens/starfinder-2e/starfinder-2e.json`**, for play with the `starfinder-2e` character sheet. A starship-combat board is left for a later decision.
- **Panels written by hand** (layout, titles and configuration):
  - a `party` panel reading the `starfinder-2e` sheet: hit points against their maximum, temporary hit points, AC, Perception, the three saves, class DC, hero points, and dying and wounded;
  - an `initiative` panel in `ordered` mode, clearing each scene;
  - a `scratch` note.
- **Reference panels generated from the journal:**
  - **Pages:** every page except the journal's own index pages and its variant rules. That means core play, GM tables, the Starfinder-specific rules and the subsystems (chases, infiltration, influence, research, victory points). Left out:
    - automatic bonus progression;
    - free archetype;
    - gradual attribute boosts;
    - proficiency without level;
    - the paragon variants;
    - level 0 characters;
    - galactic hero points.
  - **A page list in the generator** names each page taken, the book it comes from, and the panel it goes to. The repository owner checks each page's book against the published books once, and only ORC books may be named. The generator takes only listed pages and reports every page it skips. It fails when a listed page is missing.
  - **Conditions as a summary table**, using Foundry's shorter rules text with Starfinder's wording first. It is split alphabetically across two panels of one section each, so nothing needs a click.
  - **Most-used tables in untabbed panels:** checks and DCs, dying and recovery, and building encounters.
  - **Everything else in a few themed, tabbed panels:** combat, senses and exploration, skills and downtime, Starfinder, and subsystems.
  - **HTML tables become Markdown tables.** Grimoire draws those as real tables.
  - Generated by the script beside the pack converter (`scripts/foundry-pf2e/gm_screen.py`), at the same pinned commit. It reuses the converter's text cleaning and both Reserved Material denylists. It rewrites only the reference panels it owns, matched by title, and leaves every hand-written panel and every panel position as they are.
- **No random tables** in this version.
- **Credit:** `license: ORC`, a `license_url`, and an `attribution` naming every book the page list uses. The preset's README carries each book's full ORC credits.
- **Catalogue:** listed in `gm-screens/index.json` by `scripts/build_index.py`, and in the root README's GM screen preset table.

### Consequences

* Good, because a Starfinder GM applies one preset and has the party's numbers, turn order and the rules a GM screen carries, with the key tables readable without clicking.
* Good, because the text comes from the same source, commit, cleaning and denylists as the packs, and can be regenerated when Foundry corrects it.
* Good, because the party stats are validated against the `starfinder-2e` sheet by Grimoire's own contract test.
* Bad, because the journal carries no licence data. ORC rests on a hand-checked page list rather than per-item data, and a page Foundry adds or renames needs checking before it appears.
* Bad, because conditions show Foundry's summary text, not the full entry. A GM settling an edge case still opens the book or the pack.
* Bad, because the board draws on more books: *Starfinder Player Core*, *Starfinder GM Core* and *Starfinder Alien Core*. The attribution can only name them, and the full credits move to the README.
* Bad, because the generator merged for the first version (PR #38) reads condition items. It has to be reworked to read journal pages and convert tables.
* Neutral, because tabs remain on the themed panels. Grimoire's tab styling and font size are upstream's to change.

### Confirmation

* `scripts/build_index.py --check` validates the preset against `schema/gm-screen.schema.json` and finds it in `gm-screens/index.json`.
* Grimoire's `test_bundled_gm_screens.py`, in this repo's `grimoire-contract` CI job, loads the preset as a board, matches its index digest and checks every party stat against the sheet.
* Re-running the generator at the pinned commit leaves the preset unchanged.
* Tests check that:
  - every generated section comes from a listed page whose book is ORC;
  - no HTML or Foundry macro is left;
  - tables are Markdown tables;
  - no reference panel exceeds Grimoire's limits.
* Applying the preset to a Starfinder campaign in Grimoire and reading the panels, before the PR.

## Pros and Cons of the Options

### Generated from the GM Screen journal, checked page list

* Good, because the material is GM screen material: summary tables and short rules, the shape a GM wants mid-session.
* Good, because it covers what the Archives of Nethys GM screen covers, from data this fork already pins.
* Good, because it is reproducible: a regenerate-and-diff shows any drift.
* Neutral, because table conversion and journal macros (`@Embed`, merged cells) need new code. The text cleaning is shared.
* Bad, because ORC can't be read from the data. A person checks each page's book once, and the list must be kept up when Foundry changes the journal.

### Generated from condition items (first version)

* Good, because every condition carries its own book and ORC licence in the data.
* Bad, because it covers conditions only, in full text, and tried at the table it was hard to read.
* Bad, because adding DCs, actions or encounter tables this way would mean writing them by hand. They aren't items.

### Hand-written preset

* Good, because it needs no tooling.
* Bad, because dozens of tables and rules copied or summarised by hand drift from the published wording, and a summary is an interpretation the fork then owns.
* Bad, because nothing checks the text against its source after Foundry corrects it.

### Trackers-only preset

* Good, because it carries no rules text or licence questions.
* Bad, because rules lookup is most of what a GM screen is for.

## Architecture Diagram

```mermaid
flowchart LR
    F["Foundry pf2e data<br/>@ 6b1bc5f<br/>packs/sf2e/journals/gm-screen.json<br/>static/lang"] --> C["gm_screen.py<br/>page list (book, panel)<br/>text cleaning, tables → Markdown,<br/>denylists"]
    L["page list<br/>checked by the owner<br/>against the books"] --> C
    C -->|"rewrites only the<br/>reference panels it owns"| P["gm-screens/starfinder-2e/<br/>starfinder-2e.json"]
    H["hand-written panels<br/>party, initiative, scratch,<br/>all positions"] --> P
    S["character-sheets/starfinder-2e/<br/>fields + computed"] -.->|"party stats named from"| P
    P --> B["build_index.py<br/>schema + gm-screens/index.json"]
    P --> T["Grimoire contract test"]
    P --> G["GM: Board → Community presets"]
```

## More Information

* **Format reference:** [`gm-screens/README.md`](../../gm-screens/README.md) and [`schema/gm-screen.schema.json`](../../schema/gm-screen.schema.json).
  - A `reference` panel holds up to 30 `{title, text}` sections, at most 8,000 characters each and 60,000 a panel.
  - A board holds at most 60 panels.
  - Grimoire renders a section's text as Markdown with GFM tables and no HTML.
* **Topic checklist:** the [Archives of Nethys Starfinder GM screen](https://2e.aonsrd.com/gm-screen) was used to judge coverage only. No text is taken from it.
* **Out of scope here:**
  - a starship-combat board;
  - random tables;
  - any Pathfinder 2E preset;
  - the journal's variant rules;
  - Grimoire's reference panel styling.
* **Governs:** SPEC-0006.

### Clarification Log

1. **Scope:** a character board only, or a starship board too? → *Character board only*.
2. **Rules text:** generated from Foundry, hand-written, or none? → *Generated from Foundry*, like the packs.
3. **Random tables:** → *None for now.*
4. **Related ADRs:** ADR-0001 shares only the sheet → *no edge.*
5. **(Revision, after trying PR #39 in Grimoire)** Which journal pages? → *Core plus subsystems*: everything but index pages and variant rules.
6. **(Revision)** Conditions format? → *Summary table only*, no full-text tabs.
7. **(Revision)** How is a page known to be ORC? → *The owner confirms each page's book*; the generator keeps the list.
8. **(Revision)** Layout? → *Key tables in untabbed panels*, the rest grouped in themed tabbed panels.
