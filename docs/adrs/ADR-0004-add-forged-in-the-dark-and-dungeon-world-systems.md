---
status: proposed
date: 2026-12-07
decision-makers: [jonstump]
---

# ADR-0004: Add Forged in the Dark and Dungeon World sheets, starting from the Blades in the Dark SRD

## Context and Problem Statement

This fork has added Starfinder 2E only (ADR-0001 to ADR-0003). The owner now
wants to add more systems over time: **Wicked Ones** and its heroic variant
**Valiant Ones**, **Dungeon World**, and **Prowlers & Paragons**. Each one
needs a character sheet, and a content pack where the licence allows one.

Two questions must be settled before any work starts. First, what does each
game's licence allow the repository to ship? The
[character sheet licensing rules](../../character-sheets/README.md#licensing)
say a sheet may always carry its structure, but rules text only when an open
licence covers it. Second, how should the related Forged in the Dark games be
built? Grimoire has no sheet inheritance. Each sheet is a standalone JSON file,
and a content pack binds to one sheet through its `schema_id`. "Start from
Blades in the Dark" therefore cannot mean that one sheet extends another at
run time.

## Decision Drivers

* **The licence decides what ships.** A system gets a content pack only when
  an open licence covers that text. With no licence found, nothing is built.
* **Write the shared engine once.** Wicked Ones and Valiant Ones are built on
  the Forged in the Dark SRD. Their action ratings, stress, harm, clocks and
  load rules are largely the same.
* **Upstream can review it.** Every system goes to
  `grimoire-codex/community-add-ons` as its own PR (one concern per PR, as
  upstream asked on its issue 43). Plain sheets that look like the ones
  already there are easier to accept than new tooling.
* **Work within today's Grimoire format.** Nothing here should need a new
  Grimoire feature, such as sheet inheritance or packs shared across sheets.
* **Keep the fork's scope narrow.** This widens the fork past Starfinder 2E
  to the systems named here only. It is not a project-wide policy change.

## Considered Options

* **Blades SRD sheet first, then copy.** Ship a sheet for the Forged in the
  Dark SRD, then build `wicked-ones` and `valiant-ones` by copying its
  structure, as `starfinder-2e` started from `pathfinder-2e`.
* **Shared generator.** Keep one Forged in the Dark source and a small overlay
  for each game, and have a script generate every Forged in the Dark sheet's
  JSON.
* **Wicked Ones directly.** Skip the Blades sheet and build `wicked-ones`
  first. Copy it for `valiant-ones`, and add Blades later if someone asks.

## Decision Outcome

Chosen option: **"Blades SRD sheet first, then copy"**, because it gives the
shared engine a home in a sheet that is useful on its own, needs no tooling
that upstream has not seen, and leaves each game's sheet free to differ where
its rules differ.

The systems and what each may ship:

| System | Licence found | Sheet | Content pack | Status |
|---|---|---|---|---|
| Forged in the Dark SRD (Blades in the Dark) | CC BY 3.0 Unported, **SRD only** | Yes | Yes, SRD text only | First |
| Wicked Ones | CC0, from 2024-01-07, with exclusions; the Blades SRD's CC BY 3.0 credit still applies | Yes | Yes, after the scope is checked | Second |
| Valiant Ones | Part of the Wicked Ones book (v1.3 and later), so covered by its CC0 if the check confirms it | Yes, as its own sheet | Yes, its own pack | Third |
| Dungeon World | CC BY 3.0 Unported, covering the game's text | Yes | Yes | Independent |
| Prowlers & Paragons | None found | No | No | Deferred |

The rules for each:

- **Forged in the Dark SRD.** One Seven Design's
  [licensing page](https://bladesinthedark.com/node/33) puts only the SRD
  under CC BY 3.0. The Duskwall setting, its NPCs, art, maps and the core
  book's other text are excluded. The page also says the name "Blades in the
  Dark" may not appear in a product's title. The sheet is therefore named for
  the SRD, with an id like `forged-in-the-dark`. Its `attribution` carries One
  Seven Design's required text word for word, and its README records where
  that text came from. The Forged in the Dark logo is used only with the
  trademark notice the page gives. The One Seven Design and Blades in the
  Dark logos are not used.
- **Wicked Ones.** Bandit Camp's Kickstarter update says Wicked Ones was
  released under CC0 on 2024-01-07. *War for the Overworld* content and
  *Undead Awakening* (and Cass Rea's art for it) are excluded. CC0 is Bandit
  Camp's grant only. Text that comes from the Blades SRD stays under One Seven
  Design's CC BY 3.0, so the sheet and pack carry that attribution as well.
- **Valiant Ones.** It is its own sheet, `valiant-ones`, copied from
  `wicked-ones`. It has its own content pack for its callings and Strange
  Arts. A pack binds to one sheet, so the two games cannot share one.
- **Dungeon World.** It is a Powered by the Apocalypse game, not Forged in the
  Dark, so it shares nothing with the Forged in the Dark sheets and can be
  built at any point. Its text is under CC BY 3.0 Unported, crediting Sage
  LaTorra and Adam Koebel.
- **Prowlers & Paragons.** Not built. LakeSide Games, Inc. owns the game and
  its trademarks, and no open licence, SRD or fan content policy could be
  found. It is out of scope until a licence turns up. Reopening it needs a
  new ADR.
- **Before each system's spec, read the primary licence notice.** The table
  above comes partly from secondhand sources (see More Information). Before a
  system's spec is written, the licence notice in that game's own book or on
  the publisher's site is read, and the wording is recorded in the sheet's
  README.

### Consequences

* Good, because the Forged in the Dark engine (actions, attributes, stress,
  trauma, harm, armour, load, clocks, xp triggers) is designed and reviewed
  once, in a sheet that stands on its own.
* Good, because the SRD sheet is the cleanest licence case: one CC BY
  attribution with published wording.
* Good, because every sheet is plain, standalone JSON like every other sheet
  in the repository, so each upstream PR looks familiar.
* Good, because Wicked Ones and Valiant Ones can each change where their rules
  differ (dungeon and minion sheets, callings, Dark and Strange Arts) without
  breaking the other.
* Bad, because the shared engine is copied, not shared. A fix to stress or
  harm on one Forged in the Dark sheet has to be made by hand on the others.
* Bad, because it adds a sheet, Blades, that nobody asked for directly, ahead
  of the game the owner actually wants.
* Bad, because the sheet cannot carry the name "Blades in the Dark", which
  makes it harder to find for players who know the game by that name. The
  description can say it is based on Blades in the Dark. The title cannot.
* Neutral, because Prowlers & Paragons is not refused, only deferred.

### Confirmation

* Each system gets its own spec (`/sdd:spec`) before it is built. The spec
  records the licence wording read from the primary source, and lists every
  excluded item (Duskwall content, *War for the Overworld*, *Undead
  Awakening*).
* `scripts/build_index.py` fails when a sheet or pack sets `license` without
  `attribution`, so a missing credit fails CI.
* Each sheet's README holds its licence wording and its source, as the
  character sheet guide asks.
* The `wicked-ones` and `valiant-ones` specs name the `forged-in-the-dark`
  sheet as the one they were copied from, so a later fix to the shared engine
  can find the other sheets.
* Each upstream PR covers one system only, with the fork-only files stripped
  per `CLAUDE.md`.

## Pros and Cons of the Options

### Blades SRD sheet first, then copy

* Good, because the engine is settled on the simplest licence case before the
  games that build on it.
* Good, because it uses only what Grimoire already supports, and the
  repository already followed this pattern from `pathfinder-2e` to
  `starfinder-2e`.
* Good, because the result is three ordinary sheets, which are easy for
  upstream to review.
* Neutral, because the Blades sheet is extra work. It is also a sheet some
  players will use.
* Bad, because the copies drift: an engine fix has to be made on three sheets.

### Shared generator

* Good, because an engine fix lands on every Forged in the Dark sheet at once,
  and the sheets cannot drift.
* Good, because later Forged in the Dark games (Scum and Villainy, Band of
  Blades) would cost only an overlay.
* Bad, because it adds a build step and a script that upstream has to review
  and keep running. Every sheet in the repository today is written by hand.
* Bad, because overlays have to express the games' real differences, such as
  Wicked Ones' dungeon and minions, and those differences are larger than they
  first look.
* Bad, because three sheets do not justify the tooling yet. It can still be
  added later, generating the same JSON.

### Wicked Ones directly

* Good, because it ships the game the owner wants first, with one sheet less.
* Good, because Wicked Ones' CC0 grant is broader than the SRD's, so more of
  its text can go in a pack.
* Bad, because the shared engine is then designed around Wicked Ones'
  differences, and a later Blades sheet would have to remove them.
* Bad, because the licence work is harder up front. Two licences apply (CC0
  and the SRD's CC BY), and the CC0 has exclusions that are known only
  secondhand.

## Architecture Diagram

```mermaid
flowchart TD
    L{"Open licence for<br/>the text?"} -->|"No: Prowlers & Paragons"| X["Deferred<br/>no sheet, no pack"]
    L -->|Yes| V["Read the primary licence notice<br/>record wording in the spec"]
    V --> FitD{"Forged in the Dark?"}
    FitD -->|No| DW["dungeon-world sheet + pack<br/>CC BY 3.0 (LaTorra, Koebel)"]
    FitD -->|Yes| B["forged-in-the-dark sheet + pack<br/>Blades SRD, CC BY 3.0<br/>(One Seven Design)"]
    B -->|copy structure| WO["wicked-ones sheet + pack<br/>CC0 + SRD credit"]
    WO -->|copy structure| VO["valiant-ones sheet + pack<br/>CC0 + SRD credit"]
    B & WO & VO & DW --> PR["one upstream PR per system<br/>fork-only files stripped"]
```

## More Information

**Licence sources.** Each one is checked again against the primary source
before its spec is written.

* **Blades in the Dark / Forged in the Dark SRD:** One Seven Design,
  [licensing page](https://bladesinthedark.com/node/33). It covers CC BY 3.0
  Unported, the SRD only, the required attribution text, the trademark notice
  for the Forged in the Dark logo, and the ban on the Blades name in titles.
* **Wicked Ones:** the CC0 release and its exclusions come from Bandit Camp's
  [Kickstarter update](https://www.kickstarter.com/projects/banditcamp/wo-ua-hardcover/posts/4001335),
  which could not be fetched (HTTP 403), and from a third-party copy on
  [itch.io](https://boxman214.itch.io/wicked-ones-ttrpg) that gives the
  2024-01-07 date. Bandit Camp appears to have closed, and the game is no
  longer sold. The notice in the final book's credits page is the source to
  check.
* **Valiant Ones:** added in Wicked Ones v1.3, according to Bandit Camp's
  [Kickstarter update](https://www.kickstarter.com/projects/banditcamp/wicked-ones/posts/3612959).
  Whether the CC0 release covers it is unconfirmed until the book's notice is
  read.
* **Dungeon World:** the [official site](https://www.dungeon-world.com/about/)
  says only "a Creative Commons Attribution license". The version, 3.0
  Unported, comes from
  [Wikipedia](https://en.wikipedia.org/wiki/Dungeon_World) and the
  [HTML SRD](https://acodispo.github.io/Dungeon-World-HTML-SRD). Confirm it
  from the book's own notice.
* **Prowlers & Paragons:** LakeSide Games, Inc. holds the trademarks,
  according to the [Foundry system listing](https://foundryvtt.com/packages/prowlers-and-paragons).
  [LakeSide Games](https://lsgrpg.com/) and the
  [Kickstarter](https://www.kickstarter.com/projects/freedomsquadron/prowlers-and-paragons-ultimate-edition)
  were searched, and no licence or fan policy turned up.

**Related:** ADR-0001 to ADR-0003 cover Starfinder 2E only. This ADR adds no
edges to them.

**Governs:** the specs to come, one each for `forged-in-the-dark`,
`wicked-ones`, `valiant-ones` and `dungeon-world`.

**Open for the specs:**

* Whether the Blades SRD includes the playbooks' special abilities and
  items in enough detail for a content pack, or only the engine.
* Whether Wicked Ones' dungeon and minion sheets are part of the
  `wicked-ones` character sheet or a separate add-on.
* Whether a sheet title such as "Forged in the Dark (SRD)" is clear enough,
  given that the Blades name cannot be used.

### Clarification Log

1. **Scope:** the fork's notes say Starfinder 2E only. Widen it? → *Yes. Each
   new system goes upstream as its own PR.*
2. **Forged in the Dark base:** given that Grimoire has no sheet inheritance,
   how? → *Blades SRD sheet first, then copy its structure.*
3. **Valiant Ones:** one sheet with a mode, or two? → *Two sheets.*
4. **Prowlers & Paragons:** no licence found. → *Skip it for now.*
