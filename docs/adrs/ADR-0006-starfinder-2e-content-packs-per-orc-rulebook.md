---
status: proposed
date: 2026-12-13
decision-makers: [jonstump]
---

# ADR-0006: Add Starfinder 2E content packs one ORC rulebook at a time, starting with Galactic Ancestries

## Context and Problem Statement

The `starfinder-2e` sheet has two content packs, `sf2e-player-core` and
`sf2e-tech-core`. SPEC-0003 built them from Foundry VTT's pf2e system with
`scripts/foundry-pf2e/import_pf2e.py`, one pack per book. The owner wants
*Starfinder Galactic Ancestries* next. It is the largest Starfinder player
book in Foundry's data, and its ancestries, heritages and feats are in no
pack.

ADR-0005 settled the same question for Pathfinder: one pack per player-facing
ORC rulebook, built together, with each new book appended. This ADR decides
whether Starfinder follows the same rule, and which Starfinder books it
covers.

A dry run on 2026-12-13, against the Foundry checkout at `6b1bc5fd0`
(2026-12-02), appended *Starfinder Galactic Ancestries* to the `sf2e` books
map. Nothing else changed. The counts are from the converter as synced from
upstream in PR 82; the fork's earlier converter gave 188 heritages and 786
feats:

| Type | Foundry ORC items | Pack entries |
|---|---|---|
| Ancestry | 28 | 28 |
| Heritage | 190 | 187 |
| Feature (ancestry features) | 28 | 28 |
| Feat | 792 | 783 |

- **Ancestries.** The 28 ancestries run from Bantrid to Worlanisi. They
  include Starfinder's versions of the dwarf, elf, gnome, goblin, halfling,
  leshy and orc.
- **Dropped entries.** The existing filter left out twelve entries:
  - named after a setting term: the heritages Gap-Touched and Drift Delver
    Gnome, and the feats Meyel's Tailspin, Warblood of Damoritosh, Close the
    Gap, Veskarium Logistics Specialist, Swarm Tactician, Recite Gap History
    and Torag's Protection (Torag, a deity on the Pathfinder list, which
    Starfinder now reads too);
  - a rule the setting scopes: the heritage Ancient Izalguun and the feat
    Fading Presence, both on the Gap;
  - requiring one of those: the feat Ancient Izalguun Engineering.
- **Existing packs.** `sf2e-player-core` and `sf2e-tech-core` regenerated
  byte-identical.
- **Id clashes.** Only two ids took a type suffix: `prehensile-tail-feature`
  and `forgotten-heritage`.
- **Missing types.** The book has no classes, backgrounds or spells, so three
  of the converter's usual files came out empty.
- **Unseen setting terms.** A scan of the output found planet and place names
  that neither earlier book used, such as Apostae and Izalraan. The denylist
  was seeded from those two books, so it does not know them yet.

## Decision Drivers

* **The owner wants Galactic Ancestries now**, for the ancestries and
  heritages a Starfinder table picks from.
* **One rule for both systems.** The PF2E and SF2E packs share a converter,
  a pack shape and an id rule. A different rule for each system is one more
  thing for a maintainer to remember.
* **Ids are permanent.** Characters store entry ids, so a new book must not
  change an id in an existing pack.
* **Rules text only.** Paizo reserves Starfinder's setting. Galactic
  Ancestries describes 28 peoples and their worlds, so it carries more setting
  than either core book.
* **Upstream can review it.** Each book is a self-contained PR.

## Considered Options

* **One pack per player-facing SF2E ORC rulebook**, as ADR-0005 does for
  Pathfinder: `sf2e-galactic-ancestries` now, and later Starfinder rulebooks
  each as their own pack.
* **Galactic Ancestries only**, with every later Starfinder book decided in a
  new ADR.
* **One growing Starfinder expansions pack**, taking every book after the two
  core books.

## Decision Outcome

Chosen option: **"One pack per player-facing SF2E ORC rulebook"**, because it
is ADR-0005's rule applied to the converter's other system. The dry run shows
that Galactic Ancestries needs only configuration and a denylist review, and
existing ids do not move.

The details:

- **Galactic Ancestries first.** The pack is
  `content-packs/sf2e-galactic-ancestries/`. It has `"schema_id":
  "starfinder-2e"` and `"license": "ORC"`, and takes the items Foundry marks
  as *Starfinder Galactic Ancestries* under ORC. Its `attribution` carries the
  ORC notice and Paizo's attribution for the book, copied word for word from
  the owner's copy of the book, as SPEC-0009 does for Player Core 2.
- **Converter changes are configuration and data only.**
  - The `sf2e` books map gains `"Starfinder Galactic Ancestries":
    "sf2e-galactic-ancestries"`, appended after Tech Core.
  - `reserved/sf2e.txt` gains the setting terms that a review of the new
    pack's output finds.
  - A type the book does not have gets no file, rather than an empty one.
    This is the converter's one behaviour change, and it leaves the existing
    packs unchanged, because they have every type.
- **ADR-0005's build rules apply to SF2E too.**
  - Every SF2E book is built in one run.
  - New books are appended to the map, never inserted.
  - A `--book` run never publishes a pack.
  - `sf2e-player-core` and `sf2e-tech-core` must regenerate byte-identical.
    That is the regression gate, unless an added denylist term also matches
    their text. In that case the change to those packs is listed and
    reviewed on its own, not slipped in.
- **The denylist review is part of the book's work.** Before publishing:
  - the owner reads the new pack's output for setting names;
  - each term found is added to `reserved/sf2e.txt` with a comment;
  - every dropped entry is listed in the pack README, as `sf2e-player-core`
    lists its own drops.
- **Later books follow the same pattern**, each as its own pack and its own
  PR. These are the player-facing Starfinder ORC rulebooks Paizo publishes
  after this one. A new book needs only a spec, not a new ADR, unless it
  holds a kind of content the sheet's types cannot carry.
- **Out of scope:**
  - **Setting books.** *Starfinder Galaxy Guide* and *Absalom Station* are
    out, as Lost Omens books are for Pathfinder, even though Galaxy Guide has
    350 ORC player items. Their ancestries and backgrounds are tied to named
    worlds and factions, so most of them would go to the denylist.
  - **Adventure paths and player's guides**, such as *Secrets of the Swarm*
    and *Invasion's Edge*. They are setting, and their rules are scattered
    entries.
  - **GM-side books**, such as *Starfinder GM Core* and *Alien Core*.
    ADR-0007 decides them.
- **Upstream.** `sf2e-galactic-ancestries` goes upstream in a PR of its own,
  separate from the Pathfinder packs.

### Consequences

* Good, because Starfinder characters can pick any of 28 more ancestries,
  their heritages and their ancestry feats from a catalog.
* Good, because Pathfinder and Starfinder packs now follow one rule, with
  one converter and one regression gate.
* Good, because each pack's attribution matches exactly one book, and a
  server installs only the books its table uses.
* Bad, because the denylist grows with each book and needs a careful read.
  Galactic Ancestries has 1,026 entries to read, more than either core book.
* Bad, because a denylist term added for this book can also match text in an
  existing pack. That breaks the byte-identical gate, and the change has to
  be reviewed on its own.
* Neutral, because cross-book references stay as prerequisite text. An
  ancestry feat in this book that requires a Player Core feat names it, but
  does not link it.

### Confirmation

* The combined SF2E run regenerates `sf2e-player-core` and `sf2e-tech-core`
  byte-identical. Any difference is listed and caused only by a denylist
  addition.
* `scripts/build_index.py` passes. It checks ids only within a content file,
  so the combined build and the byte-identical gate are what keep ids stable.
* The `sf2e-galactic-ancestries` README lists the dropped entries and the
  denylist terms added for the book.
* The pack holds only the types the book has, with no empty files.
* A Galactic Ancestries character is built on the sheet from the pack before
  the upstream PR.
* `grimoire-contract` passes in CI.

## Pros and Cons of the Options

### One pack per player-facing SF2E ORC rulebook

* Good, because it matches ADR-0005 and the two SF2E packs that exist.
* Good, because each attribution is one book's, word for word.
* Good, because a later book is a spec and a configuration line, not a new
  decision.
* Bad, because the combined-build rule (append, never insert, never publish
  from `--book`) now binds two systems.

### Galactic Ancestries only

* Good, because it is the narrowest change.
* Bad, because the next Starfinder rulebook would repeat this decision with
  nothing new to decide.
* Bad, because it leaves Starfinder without the rule Pathfinder has, for no
  reason.

### One growing Starfinder expansions pack

* Good, because a table installs one pack for all the expansions.
* Bad, because its `attribution` has to name every book, and a table cannot
  leave a book out.
* Bad, because its name and README stop describing a single book.
* Bad, because each new book changes a published pack, which makes each
  upstream PR harder to review.

## Architecture Diagram

```mermaid
flowchart LR
    F["foundryvtt/pf2e checkout<br/>packs/sf2e/*<br/>publication.title + license"] --> C["import_pf2e.py --system sf2e<br/>one run, all books<br/>shared id namespace"]
    R["reserved/sf2e.txt<br/>+ terms from the new book's review"] --> C
    C -->|"book 1 (byte-identical gate)"| P1["sf2e-player-core"]
    C -->|"book 2 (byte-identical gate)"| P2["sf2e-tech-core"]
    C -->|"book 3: Galactic Ancestries"| P3["sf2e-galactic-ancestries<br/>(new: ancestry, heritage,<br/>feature, feat)"]
    C -.->|"later, appended in order"| PN["later SF2E rulebooks"]
    P1 & P2 & P3 & PN -->|"schema_id"| S["starfinder-2e sheet<br/>(unchanged)"]
    B["build_index.py<br/>ids unique per file"] -.->|validates| P1 & P2 & P3 & PN
```

## More Information

* **Precedent:** [ADR-0005](ADR-0005-pathfinder-2e-content-packs-per-orc-rulebook.md)
  makes the same decision for Pathfinder, and SPEC-0003 REQ "One Foundry
  Converter for Both Systems" defines the shared converter.
* **Data:** [foundryvtt/pf2e](https://github.com/foundryvtt/pf2e), as a local
  sparse checkout at `6b1bc5fd0` (2026-12-02). Counts of ORC items per
  Starfinder book in the player-content directories:

  | Book | Items |
  |---|---|
  | Galactic Ancestries | 1,038 |
  | Player Core | 916 |
  | Tech Core | 503 |
  | Galaxy Guide | 350 |
  | Every other book | fewer than 140 each |
* **Licence:** the [ORC License](https://paizo.com/orclicense). Each pack's
  attribution is copied from its book's ORC notice, not from Foundry.
* **Governs:** a spec to come for `sf2e-galactic-ancestries`, which can follow
  SPEC-0009's shape.
* **Updated 2026-12-13** after the upstream sync (PR 82): the dry-run counts
  and dropped entries above are from the synced converter, which reads
  `reserved/pf2e.txt` as well as `reserved/sf2e.txt` for Starfinder and keeps a
  rule sentence by taking out only the phrase naming the setting. Upstream also
  dropped the build's cross-pack id check. The decision is unchanged.
