---
status: proposed
date: 2026-12-06
decision-makers: [jonstump]
related: [ADR-0002]
---

# ADR-0003: Starfinder 2E note templates as hand-written structure in their own `templates/starfinder-2e/` folder

## Context and Problem Statement

A Grimoire **note template** is a markdown file a GM downloads into a campaign and creates wiki pages from (see [`docs/note-templates.md`](../note-templates.md)). It fetches nothing and runs nothing: a manifest (`<id>.yml`) and a page body (`<id>.md`) with optional frontmatter. This repository has generic templates (session recap, location, faction, quest hook), three for D&D 5e (NPC, magic item, spell) and three for Draw Steel (encounter, montage test, negotiation). It has none for Starfinder 2E.

A Starfinder 2E GM prepares things the generic pages don't cover: a starship scene with crew roles and phases, a victory point subsystem, an encounter built from a threat budget, a hazard with its Stealth and Disable DCs, a star system, a starport, a tech item. How should this fork give them pages to start from, and where should the content in those pages come from?

## Decision Drivers

* **Useful at the table.** A GM fills in a template while prepping. The value is the headings, tables and fields that match how Starfinder 2E games are run.
* **Rules text is not ours to copy.** The format guide says "structure and field names are fine; do not paste rules text or statblocks out of a published book". Starfinder 2E's rules are published under the ORC License, and a template has nowhere to put a book's credits.
* **Consistent with the repository's own templates.** Hand-written structure, blank fields, an embed placeholder for the source book, no placeholder substitution.
* **No change to Grimoire or to upstream templates.** The manifest schema, the index generator and CI already handle a new system folder.
* **Stay inside this fork's scope.** Starfinder 2E only. Pathfinder 2E templates are deferred, and a later decision can add them.

## Considered Options

* **Hand-written structure, in a new `templates/starfinder-2e/` folder.** One directory per template, `id: sf2e-<name>`, `system: Starfinder 2e`.
* **Pre-filled from Foundry's `sf2e` data**, by a generator at the pinned commit, as the GM screen preset does.
* **Starfinder sections added to the generic templates**, so there is no Starfinder folder.
* **No Starfinder templates.** A GM uses the generic pages and writes the rest by hand.

## Decision Outcome

Chosen option: **hand-written structure in `templates/starfinder-2e/`**, because it gives a Starfinder GM pages shaped for their game without a licence question or a generator, and it is the same kind of template this repository already ships.

Its shape:

- **One folder, `templates/starfinder-2e/`**, with a `_folder.yml` naming it "Starfinder 2e". One directory per template inside it, each with a manifest and a body, as in `docs/note-templates.md`.
- **Ids carry an `sf2e-` prefix** (`sf2e-starship-scene`), matching `5e-` and `ds-`. Every manifest sets `system: Starfinder 2e`, `author: jonstump` and `kind: note-template`.
- **Eight templates**, filed under the existing categories:
  - **Encounters:** Starship Scene, Victory Point Subsystem, Encounter, Hazard.
  - **Locations:** Star System / Planet, Station / Starport.
  - **Items:** Item (tech and augmentation).
  - **Characters:** Creature / NPC.
  The first four are the priority.
- **Structure only.** Headings, tables and bare fields. Where the repository's other templates show one worked example, a Starfinder template may too, but it states no book rules text, no statblock and no table copied from a book. DC and threat tables are left for the GM to fill in.
- **A source line** at the end of each body: `*Source: [[book:BOOK-ID:PAGE]]*`.
- **Starship templates use values the fork has already settled** for its starship sheet, so a Starship Scene and the starship sheet agree on field names.
- **Registered in `templates/README.md`**, and in `templates/index.json` by CI, which is not hand-edited.
- **No new CI, schema or Grimoire change.**

### Consequences

* Good, because a Starfinder GM gets pages shaped for starship scenes, victory point subsystems and the rest, from the template browser.
* Good, because nothing in a template is copied from a book, so there is no licence list to keep or check.
* Good, because the work is eight small markdown and manifest pairs. Nothing runs, so there is nothing to regenerate.
* Good, because it follows the existing layout, so the change could go upstream as an SF2E-only PR.
* Bad, because the templates carry no numbers: a GM looks up DCs and threat budgets in the book and types them in.
* Bad, because field names are chosen by hand and can drift from the books' terms. A review against the books is the only check.
* Neutral, because a Pathfinder 2E GM can use these pages, but they are not written for that game, and no PF2E templates ship.

### Confirmation

* `scripts/build_index.py --check` (or the repository's equivalent for `templates/`) validates every manifest against `schema/note-template.schema.json` and finds each template in `templates/index.json`.
* Each manifest's `id` matches its directory name, and each body parses as Grimoire's wiki import expects: optional frontmatter with `title`, `icon` and `visibility`, then markdown.
* A review of each body checks that it contains no rules text, statblock or table copied from a published book.
* Importing each template into a Starfinder campaign in Grimoire and creating a page from it, before the PR.

## Pros and Cons of the Options

### Hand-written structure in `templates/starfinder-2e/`

* Good, because it is the kind of template the repository already has, which keeps the PR small and reviewable.
* Good, because no book text is involved, so no ORC credits are needed.
* Good, because a GM can edit the page freely after creating it.
* Neutral, because the page is a skeleton. The GM's own prep is the content.
* Bad, because every field name is a judgement call that nothing checks.

### Pre-filled from Foundry's `sf2e` data

* Good, because the DC, XP and threat tables come from the same source and commit as the packs, and match the books.
* Good, because it can be regenerated when Foundry corrects the data.
* Bad, because a template body is plain markdown with no place for book credits, so the ORC attribution has nowhere to live.
* Bad, because it needs a generator, a checked page list and tests, for pages the GM overwrites with their own prep.
* Bad, because a pre-filled table is more to delete than a blank one is to fill in.

### Starfinder sections added to the generic templates

* Good, because there is no new folder to maintain.
* Bad, because the generic templates are system-agnostic on purpose, and the format guide has system-specific ones live under their system.
* Bad, because it changes templates upstream owns, which this fork does not do.
* Bad, because the Starfinder sections would show up for every game.

### No Starfinder templates

* Good, because there is nothing to write or review.
* Bad, because a Starfinder GM keeps writing starship scenes, subsystems and hazards from a blank page, and the generic pages don't have the fields they need.

## Architecture Diagram

```mermaid
flowchart LR
    GM[GM in Grimoire] -->|Templates browser| IDX[templates/index.json]
    IDX -->|lists| FOLDER[templates/starfinder-2e/]
    FOLDER --> T1[sf2e-starship-scene]
    FOLDER --> T2[sf2e-victory-point-subsystem]
    FOLDER --> T3[sf2e-encounter]
    FOLDER --> T4[sf2e-hazard]
    FOLDER --> T5[four more]
    T1 --> M[manifest .yml + body .md]
    CI[CI: build_index + schema check] -->|generates| IDX
    CI -->|validates| M
    M -->|download, then create page| WIKI[Campaign wiki page]
```

## More Information

- Format reference: [`docs/note-templates.md`](../note-templates.md) and [`schema/note-template.schema.json`](../../schema/note-template.schema.json).
- Related: [ADR-0002](ADR-0002-starfinder-2e-gm-screen-preset.md), which took the opposite route for rules text because a GM screen is a rules reference. A note template is a prep page, so it carries structure and leaves the rules in the book.
- Pathfinder 2E templates are deferred. A later ADR can add them under `templates/pathfinder-2e/`.
- This ADR will be formalised as SPEC-0007.
