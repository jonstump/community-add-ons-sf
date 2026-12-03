# Starfinder 2e Starship

A starship sheet for **Starfinder Second Edition** tactical starship combat,
with a custom HTML layout. A starship is not a character, so it has its own
sheet beside the [`starfinder-2e`](../starfinder-2e/) character sheet.

## What it covers

Three pages: **Ship**, **Stations** and **Bays**.

- **Identity:** the ship's name, class or model, frame (Bulwark, Explorer,
  Skirmisher or Other), level and player.
- **Frame statistics:** pick a frame and a level, and Hull Points, Shield
  Points, frame AC, the base Fortitude, Reflex and Will, Speed, sensor range and
  expansion bay slots fill in. Each one is marked as filled in, and you can type
  over it.
- **Armor Class and saves**, each worked out beside the terms that change it:
  the pilot's Piloting DC, the pilot's console's Helmed bonuses, Evade and
  cover.
- **Hull, shields and damage:** current and maximum Hull and Shield Points,
  compromised as ten boxes with its recovery DC, and wrecked. The sheet warns
  when compromised reaches 10, because the ship is destroyed.
- **Battle stations:** one row per station, with its number (P), type, name,
  grade, upgrades, a default upgrade for the frame's fixed stations, and a
  gunnery station's weapon damage, range and traits. Grade fills in from the
  station type and the ship's level.
- **Expansion bays**, with notes and a **Free** box for a bay that takes no
  slot, and the slots used against the ship's slots. The sheet warns when more
  slots are used than the ship has.
- Traits (default `Medium, Tech`), immunities (default: the standard starship
  immunities) and resistances, as editable text.

On a phone the sheet has its own layout, `starfinder-2e-starship.mobile.html`
and `.mobile.css`, with the same values in one column across four tabs:
**Combat** (Hull and Shield Points, compromised and wrecked, Armor Class and the
saves: what a round reaches for), **Stations** (each station a card, then the
list that adds, removes and reorders them), **Bays** and **Ship** (name, frame,
level and profile).

A default upgrade belongs only to a default station. On the desktop the
station table leaves that column out and lists the default stations' upgrades
below it. On a phone a station's card shows its default upgrade only once it is
ticked Default.

The sheet needs no content pack, and nothing here is generated from Foundry VTT,
which has no starship data.

## Where each value comes from

Rules source: *Starfinder Tech Core*, "Tactical Starship Combat", as published
on Archives of Nethys (<https://2e.aonsrd.com/rules/1329>). The sheet holds
numbers and formulas only, no rules text.

| Value | How it is worked out |
| --- | --- |
| Hull Points max, Shield Points max, frame AC, base Fortitude, Reflex and Will, Speed | Looked up from the frame's "Statistics by Level" table (Bulwark, Explorer and Skirmisher frames) at the ship's level. Frame Other leaves them for you to type |
| Current Hull and Shield Points | Start at their maximums |
| Sensor range | The frame's sensor range (Bulwark 5, Explorer 6, Skirmisher 4) at every level, since the tables give no later values |
| Expansion bay slots | 4, for every frame |
| Helmed AC and Helmed Reflex bonuses | The pilot's console's bonus at the ship's level: AC +1 from level 5, +2 from 11, +3 from 18; Reflex +1 from level 8, +2 from 14, +3 from 18 |
| Helmed Fortitude and Will bonuses | 0, for you to set |
| Armor Class | The higher of frame AC and the pilot's Piloting DC, plus the Helmed AC bonus, plus the higher of Evade (+1 or +2) and cover |
| Fortitude, Will | Base plus its Helmed bonus |
| Reflex | Base plus its Helmed bonus, plus the cover bonus while in cover |
| Cover bonus | +4, the value the printed starship sheet gives cover. It is editable, because the Stick To Cover action gives +2 |
| Recovery DC | 10 + compromised, while compromised is above 0 |
| Station grade | The ship level at which each grade starts, on the Weapons track (Gunnery, Drone Console) or the Systems track (Pilot's Console, Generator, Scanners, Magic Conduit), from "Battle Stations". Other gets no grade |
| Slots used | Bays not marked Free |

The frame tables, grade tracks and Helmed bonuses are kept as data in
[`scripts/starfinder-2e-starship/generate.py`](../../scripts/starfinder-2e-starship/generate.py),
which cites each table and writes the formulas into the sheet. Correct a table
there and rerun it; do not edit the generated formulas by hand.

**Every value can be set by hand.** A value filled in from the frame, level or
station type shows a marker; type over it and it is yours, and the marker resets
it. Homebrew frames, other books and errata are entered the same way.

## Licence

Starfinder Second Edition's rules, *Starfinder Tech Core* among them, are
available under the **ORC License**.

The credit Grimoire displays, reproduced in `attribution`:

> This product is based on the Starfinder Second Edition rules, published by
> Paizo Inc. under the ORC License. Starfinder is a trademark of Paizo Inc. See
> https://paizo.com/orclicense.

- Licence: <https://paizo.com/orclicense>

This wording is the one the [`starfinder-2e`](../starfinder-2e/) sheet uses,
which follows the ORC notice Paizo publishes. Archives of Nethys lists Tech Core
under its ORC notice. The sheet reproduces the structure of a starship record,
not rules text. Its look is its own: it includes no artwork, logos, or the
printed starship sheet's layout, shapes or trade dress.
