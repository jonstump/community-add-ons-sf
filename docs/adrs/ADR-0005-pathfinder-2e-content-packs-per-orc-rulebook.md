---
status: proposed
date: 2026-12-08
decision-makers: [jonstump]
---

# ADR-0005: Add Pathfinder 2E content packs one ORC rulebook at a time, starting with Player Core 2

## Context and Problem Statement

The `pathfinder-2e` sheet has one content pack, `pf2e-player-core`, which
covers *Pathfinder Player Core* only. The owner wants to store a character
built with *Player Core 2*, whose classes, ancestries, feats and spells are
not in any pack. Typing them all in as freeform entries would work, but the
data already exists: Foundry VTT's pf2e system holds the text, records each
item's book and licence, and is converted by `scripts/foundry-pf2e/import_pf2e.py`.
SPEC-0003 already made that converter build several books into separate packs
for Starfinder.

The question is how to bring in Player Core 2, and which other Pathfinder
books follow it.

A dry run of the converter, against a Foundry checkout at commit `6b1bc5fd0`
(2026-12-02), built Player Core 2 with no code changes beyond configuration.
These counts are from the converter as synced from upstream on 2026-12-13
(PR 82); the first run, on 2026-12-08, gave 57 heritages, 968 feats and 170
spells:

| Type | Entries |
|---|---|
| Ancestry | 8 |
| Heritage | 56 |
| Background | 23 |
| Class | 8 |
| Feature | 185 |
| Feat | 967 |
| Spell | 169 |

The ancestries are Catfolk, Hobgoblin, Kholo, Kobold, Lizardfolk, Ratfolk,
Tengu and Tripkee. The classes are Alchemist, Barbarian, Champion,
Investigator, Monk, Oracle, Sorcerer and Swashbuckler. The Reserved Material
filter left out four entries: Boneyard's Call, named after the Boneyard, and
Duskwalker Lore, Stormtossed Tengu and Astral Projection, whose rules the
setting scopes. Eleven names clash
with Player Core entries of another type, such as the Reactive Strike feat
against the Reactive Strike feature. Because both books are built in one run,
these clashes were given type suffixes, and no Player Core id changed.

## Decision Drivers

* **The owner needs Player Core 2 now** to store a real character.
* **One book, one licence notice.** Each ORC book carries its own Paizo
  attribution, so a pack per book keeps each attribution exact, as the SF2E
  packs do.
* **Ids are permanent.** Characters store entry ids, so adding a book must
  never change an id in an existing pack.
* **Rules text only.** Paizo keeps its setting as Reserved Material. The more
  setting a book holds, the more the converter has to cut and the more review
  it needs.
* **Upstream can review it.** The `pathfinder-2e` sheet and
  `pf2e-player-core` pack are upstream's. New packs should not change them.

## Considered Options

* **One pack per ORC rulebook**, built together by the existing converter:
  `pf2e-player-core-2` now, and other player-facing rulebooks later.
* **Grow `pf2e-player-core`** into a single Pathfinder pack that takes each
  new book.
* **Player Core 2 only**, deciding every later book in its own ADR.

## Decision Outcome

Chosen option: **"One pack per ORC rulebook"**, because the converter already
builds one pack per book with a shared id namespace, so Player Core 2 costs a
configuration entry and a review rather than new code. Each pack keeps its
book's exact attribution, and existing ids never change.

The details:

- **Player Core 2 first.** A pack, `content-packs/pf2e-player-core-2/`, with
  `"schema_id": "pathfinder-2e"` and `"license": "ORC"`, takes the items that
  Foundry marks as *Pathfinder Player Core 2* under ORC. Its `attribution`
  carries the ORC notice and Paizo's Player Core 2 attribution, word for word.
- **Converter changes are configuration only.** The `pf2e` system gains the
  book `"Pathfinder Player Core 2": "pf2e-player-core-2"`. Its tradition map
  gains Oracle (Divine), Sorcerer (chosen, from the bloodline) and Champion
  (Divine, for its devotion spells). The id-claiming logic is unchanged.
- **The packs are always built together.** Books are claimed in the order of
  the `books` map, so Player Core keeps the plain slugs and later books take
  suffixes. A run with `--book` builds one book with a fresh id namespace and
  can produce different suffixes, so it MUST NOT be used to publish a pack.
  The build checks ids only within a content file (Grimoire keys an entry by
  pack, content type and id), so this rule and the byte-identical gate are
  what keep ids stable.
- **`pf2e-player-core` stays byte-identical.** Regenerating it in the
  combined run gives the same files as today. That is the regression gate.
- **Later books follow the same pattern, each as its own pack and PR.** These
  are the player-facing ORC rulebooks Foundry records:
  - *Howl of the Wild*
  - *War of Immortals*
  - *Battlecry!*
  - *Impossible Magic*
  - *Dark Archive (Remastered)*
  - *Guns & Gears*
  - *Treasure Vault (Remastered)*

  Each one is appended to the `books` map. Each needs a review of its
  Reserved Material drops, and a check that the sheet's content types hold its
  items (for example, *Guns & Gears* firearms and *Battlecry!* tactics).
- **Out of scope:**
  - **Lost Omens books, adventure paths and player's guides.** They are mostly
    setting, which is Reserved Material, and their rules are scattered
    entries.
  - **OGL books** (*Core Rulebook*, *Advanced Player's Guide*, *Rage of
    Elements* and others). They are under a different licence.
  - **GM-side books.** *GM Core* and *Monster Core* hold no content that the
    character sheet picks from.
- **Upstream.** `pf2e-player-core-2` goes upstream in a PR of its own,
  separate from the Starfinder PRs. Each later book is its own PR.

### Consequences

* Good, because Player Core 2 characters can pick their class, ancestry,
  feats and spells from a catalog, which is the owner's immediate need.
* Good, because the converter barely changes, and the SF2E work already
  tested its multi-book path.
* Good, because each pack's attribution matches exactly one book, and a
  server installs only the books its table uses.
* Good, because existing characters' ids are untouched, which the
  byte-identical gate proves.
* Bad, because every pack must be regenerated together. Publishing one book
  alone from a `--book` run could shift suffixed ids.
* Bad, because a later book that Foundry inserts earlier in the map would
  shift ids. New books must be appended, never inserted.
* Bad, because more packs means more to keep in step with Foundry's errata,
  and each regeneration touches every PF2E pack's files, even unchanged ones.
* Neutral, because the cross-book references (an archetype in one book
  requiring a feat from another) stay as prerequisite text. The
  `pathfinder-2e` sheet does not link entries across packs.

### Confirmation

* The combined converter run regenerates `pf2e-player-core` byte-identical to
  today's committed files.
* `scripts/build_index.py` passes.
* The `pf2e-player-core-2` README lists the entries it drops as Reserved
  Material. Today that is Boneyard's Call, Duskwalker Lore, Stormtossed Tengu
  and Astral Projection.
* The owner's Player Core 2 character is built on the sheet from the pack
  before the upstream PR.
* `grimoire-contract` passes in CI.

## Pros and Cons of the Options

### One pack per ORC rulebook

* Good, because it matches the precedent of `pf2e-player-core` and the two
  SF2E packs.
* Good, because each attribution is one book's, word for word.
* Good, because tables choose which books to allow by installing packs, the
  same way Grimoire's rulesets limit content.
* Bad, because it adds a combined-build rule (build every book together,
  append books, never insert) that a maintainer has to know.

### Grow `pf2e-player-core`

* Good, because there is one pack to install and one id namespace by
  construction.
* Bad, because the pack's name and README stop describing what it holds.
* Bad, because its `attribution` has to list every book, and a table cannot
  leave a book out.
* Bad, because it changes an upstream pack's meaning, which upstream did not
  ask for.

### Player Core 2 only

* Good, because it is the narrowest change and meets the owner's need.
* Bad, because every later rulebook would repeat the same decision in a new
  ADR, with nothing new to decide.
* Neutral, because the chosen option still ships Player Core 2 alone first,
  so this option differs only in what the record allows next.

## Architecture Diagram

```mermaid
flowchart LR
    F["foundryvtt/pf2e checkout<br/>packs/pf2e/*<br/>publication.title + license"] --> C["import_pf2e.py --system pf2e<br/>one run, all books<br/>shared id namespace"]
    R["reserved/pf2e.txt<br/>Reserved Material denylist"] --> C
    C -->|"book 1: Player Core<br/>(byte-identical gate)"| P1["pf2e-player-core"]
    C -->|"book 2: Player Core 2"| P2["pf2e-player-core-2<br/>(new)"]
    C -.->|"later, appended in order"| PN["pf2e-howl-of-the-wild,<br/>pf2e-war-of-immortals, …"]
    P1 & P2 & PN -->|"schema_id"| S["pathfinder-2e sheet<br/>(upstream, unchanged)"]
    B["build_index.py<br/>ids unique per file"] -.->|validates| P1 & P2 & PN
```

## More Information

* **Data:** [foundryvtt/pf2e](https://github.com/foundryvtt/pf2e), as a local
  sparse checkout at `6b1bc5fd0` (2026-12-02). Counts of ORC items per book in
  the player-content directories put Player Core 2 at 1,420, the most after
  Player Core (1,608).
* **Licence:** the [ORC License](https://paizo.com/orclicense). Each pack's
  attribution is copied from its book's ORC notice, not from Foundry.
* **Governs:** a spec to come for `pf2e-player-core-2`, which can follow
  SPEC-0003 "Two One-Book Packs" and "One Foundry Converter for Both Systems".
* **Scope:** this widens the fork again, after ADR-0004 (in review), to
  Pathfinder 2E content packs. The upstream `pathfinder-2e` sheet itself is
  not changed.

### Clarification Log

1. **Books:** → *Player Core 2 first, plus the player-facing ORC rulebooks as
   later packs. Lost Omens and adventure paths stay out.*
2. **Packaging:** → *One pack per book.*
3. **Upstream:** → *Its own upstream PR.*
4. **Edges:** → *None. ADR-0003 is only incidentally related.*
* **Updated 2026-12-13** after the upstream sync (PR 82). Upstream dropped
  `build_index.py`'s cross-pack id check (commit `157ed46`), and its converter
  now takes only the phrase naming the setting out of a rule sentence, leaving
  out an entry whose rule the setting scopes. The dry-run counts, the dropped
  entries and the confirmation above reflect that. The decision is unchanged.
