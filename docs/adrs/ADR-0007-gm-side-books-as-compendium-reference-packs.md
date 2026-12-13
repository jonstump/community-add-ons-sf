---
status: proposed
date: 2026-12-13
decision-makers: [jonstump]
---

# ADR-0007: Bring GM-side PF2E and SF2E books in later, as read-only Compendium reference packs

## Context and Problem Statement

ADR-0005 left *GM Core* and *Monster Core* out, because they "hold no content
that the character sheet picks from". ADR-0006 does the same for Starfinder's
*GM Core* and *Alien Core*. That is true of the sheets. The `pathfinder-2e`
and `starfinder-2e` sheets pick ancestries, heritages, backgrounds, classes,
features, feats and spells. Gear is a free list, and there are no creatures.

It is not the whole picture, though. A content pack can also declare **its
own content types** in `_meta.json`, for reference material no sheet picks
from (`content-packs/README.md`, "A pack's own content types"). Grimoire 1.12.0
and later shows those types, read-only, in a library system's **Compendium**
tab. The two D&D SRD packs use this for their conditions, rules and monsters.
So a GM-side book can be useful without touching a sheet. A GM can look up a
magic item, a hazard or a creature next to the campaign.

There is a related gap. No pack carries any equipment at all, not even
*Player Core*'s weapons, armor and gear, or *Tech Core*'s.

Foundry's data has all of it, in directories the converter does not read yet:

| System | Directory | Holds |
|---|---|---|
| pf2e | `equipment` | ~6,000 items from every book (weapons, armor, gear, consumables, magic items) |
| pf2e | `hazards` | ~50 |
| pf2e | `pathfinder-monster-core`, `-monster-core-2`, `pathfinder-npc-core` | ~490, ~450, ~270 creatures |
| sf2e | `equipment` | ~1,160 items |
| sf2e | `alien-core-bestiary` | ~250 creatures |

These are file counts at commit `6b1bc5fd0`, and they include folder files.
Each item records its book and licence, as the player items do.

The question is whether GM-side books get packs at all, in what form, and
when.

## Decision Drivers

* **Usefulness.** The Compendium is where a table reads rules content. Today
  the PF2E and SF2E systems show only what a character picks.
* **Sheets stay upstream's.** The fork does not change the `pathfinder-2e`
  sheet, and changing the `starfinder-2e` sheet's content types would reshape
  what characters store.
* **Cost.** Each new type needs a content-type design, converter code for a
  new Foundry data shape (equipment, hazard and creature data differ from
  feats), and Reserved Material review. GM-side books carry the most setting.
* **Priority.** The owner's characters need the player books first:
  *Player Core 2* (ADR-0005) and *Galactic Ancestries* (ADR-0006).
* **The same rules as the player packs.** One book per pack, ORC only,
  permanent ids, a committed converter.

## Considered Options

* **Compendium reference packs, built after the player books.** Each GM-side
  book becomes a pack whose types the pack declares itself, shown read-only
  in the Compendium.
* **Add the types to the sheets**, so characters can pick equipment from a
  catalog and the same entries feed the Compendium.
* **Keep GM-side books excluded**, as ADR-0005 and ADR-0006 left them.

## Decision Outcome

Chosen option: **"Compendium reference packs, built after the player books"**.
It makes GM-side content useful with no sheet change and uses a mechanism
Grimoire already supports and upstream already uses. Deferring it keeps the
owner's current need first.

The details:

- **The pack declares its types; the sheets do not change.** Each reference
  type goes in the pack's `_meta.json` under `content_types`. It is shaped
  like a sheet content type, with text and number fields and long prose in a
  `textarea` named `description`. Because the sheet wins any name clash, the
  types use names the sheets do not declare.
- **The order of work, each step its own spec and PR:**
  1. **Equipment.**
     - The type is an `item`, holding at least name, level, price, Bulk,
       traits, usage and description.
     - It is added to the existing per-book packs for each book's own items:
       `pf2e-player-core`, `sf2e-player-core` and `sf2e-tech-core`.
     - It is also added to new `pf2e-gm-core` and `sf2e-gm-core` packs, for
       their magic items and treasure.
     - Equipment comes first because players and GMs both use it, and the
       player books already have packs.
  2. **Hazards**, from *GM Core*, as a `hazard` type.
  3. **Creatures**, from *Monster Core*, *Monster Core 2*, *NPC Core* and
     *Alien Core*, as a `creature` type. Each book gets its own pack
     (`pf2e-monster-core` and so on), as the player packs do.
- **Existing packs grow, but nothing changes.** Adding an `item.json` and a
  `content_types` entry to a published pack adds files and keeps every
  existing entry and id. The README calls this safe, because older Grimoire
  releases store the entries as written. The byte-identical gate of
  ADR-0005 and ADR-0006 still applies to the files that exist.
- **One converter.** `import_pf2e.py` gains a builder per new type, reading
  the extra Foundry directories. Ids are claimed in the same shared namespace
  per system. Books are still built in one run and appended, never inserted.
- **Rules text only, with a harder review.**
  - GM-side books hold the setting's gods, nations and artifacts.
  - Named relics, artifacts and deity-linked items are Reserved Material, and
    so are the creatures and NPCs named after the setting. The denylist
    filter drops them.
  - Each pack's README lists what was dropped.
- **Statblocks are reference text, not a rules engine.** A creature is stored
  as a record of its numbers and abilities for reading. The Compendium does
  not roll or apply it, as SPEC-0001 "Record and Arithmetic, Not Procedure"
  holds for sheets.
- **Grimoire version.** A reference type needs Grimoire 1.12.0 or later to
  show. Each pack's README says so.
- **Not started until** `pf2e-player-core-2` and `sf2e-galactic-ancestries`
  are merged. Each step above then gets its own spec.

### Consequences

* Good, because a table running Pathfinder or Starfinder gets magic items,
  hazards and creatures in the Compendium, which nothing offers today.
* Good, because the sheets and what characters store are untouched.
* Good, because equipment from the player books, the largest gap, is filled
  first.
* Bad, because each type is real converter work, not a configuration line.
  Equipment alone has weapons, armor, shields, consumables and worn items,
  each with different Foundry fields.
* Bad, because the GM-side packs are the largest so far, so they need the
  most Reserved Material review and the most bytes in the catalogue.
* Bad, because published packs gain files, which makes their upstream PRs
  larger than one new pack would be.
* Neutral, because equipment in the Compendium does not let a character pick
  gear from a catalog. That would need the sheet change this ADR declines.

### Confirmation

* Each step's spec defines its content type, and its pack validates under
  `build_index.py`, including ids unique per `schema_id`.
* After equipment is added, the existing entries in each existing pack are
  byte-identical, and only `item.json` and `_meta.json` change.
* A Grimoire 1.12.0+ server with the pack linked to a library system shows
  the new type, read-only, in the Compendium tab.
* Each pack's README lists its Reserved Material drops.
* `grimoire-contract` passes in CI.

## Pros and Cons of the Options

### Compendium reference packs, built after the player books

* Good, because it uses a documented pack feature that upstream already uses
  for the D&D SRD.
* Good, because no sheet changes, so upstream's `pathfinder-2e` sheet stays
  as it is.
* Good, because each book stays its own pack and PR.
* Bad, because the Compendium is reference only. Players still type their
  gear into the sheet's list.
* Bad, because it adds converter code for three new data shapes.

### Add the types to the sheets

* Good, because characters could pick gear from a catalog, with the same
  entries in the Compendium.
* Bad, because it changes upstream's `pathfinder-2e` sheet, which the fork
  does not change, and reshapes what `starfinder-2e` characters store.
* Bad, because gear on the sheet carries state (quantity, invested, ammo) that
  a catalog entry would have to fit. That is a sheet design question, not a
  content question.

### Keep GM-side books excluded

* Good, because it costs nothing.
* Bad, because the Compendium for PF2E and SF2E stays limited to character
  options, and no pack carries equipment at all.
* Bad, because the reason ADR-0005 gave, that the sheet does not pick this
  content, misses the pack's own content types.

## Architecture Diagram

```mermaid
flowchart LR
    subgraph foundry["foundryvtt/pf2e checkout"]
        PE["packs/*/equipment"]
        PH["packs/pf2e/hazards"]
        PB["packs/pf2e/pathfinder-monster-core*<br/>packs/pf2e/pathfinder-npc-core<br/>packs/sf2e/alien-core-bestiary"]
    end
    PE & PH & PB --> C["import_pf2e.py<br/>+ item, hazard, creature builders<br/>same id namespace, same denylist"]
    C -->|"1. item.json + content_types"| EX["existing packs<br/>pf2e-player-core, sf2e-player-core, sf2e-tech-core"]
    C -->|"1–2. items, hazards"| GM["pf2e-gm-core, sf2e-gm-core"]
    C -->|"3. creatures"| MC["pf2e-monster-core, pf2e-npc-core,<br/>sf2e-alien-core, …"]
    EX & GM & MC -->|"pack's own content types"| CP["Grimoire Compendium tab<br/>(read-only, 1.12.0+)"]
    EX -.->|"sheet types unchanged"| S["pathfinder-2e / starfinder-2e sheets"]
```

## More Information

* **Mechanism:** `content-packs/README.md`, "A pack's own content types", and
  the `dnd-5e-srd` and `dnd-5e-srd-5-1` packs, which declare `condition`,
  `rule` and `monster`.
* **Related:** [ADR-0005](ADR-0005-pathfinder-2e-content-packs-per-orc-rulebook.md)
  and [ADR-0006](ADR-0006-starfinder-2e-content-packs-per-orc-rulebook.md)
  exclude GM-side books from the player-pack rule. This ADR decides them.
* **Conditions** are left out here. The Starfinder GM screen (ADR-0002)
  already generates them for the screen, and a `condition` type could join
  the equipment step if a spec finds it worth it.
