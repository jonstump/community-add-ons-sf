# Forged in the Dark

A character sheet for games built on the **Forged in the Dark** engine, from
the Blades in the Dark System Reference Document (SRD), with custom desktop and
phone layouts.

## What it covers

Three pages: **Character**, **Abilities & XP** and **Gear & Notes**.

- **Twelve actions** under **Insight**, **Prowess** and **Resolve**, each drawn
  as four dots. An attribute's rating is worked out as the number of its
  actions with at least one dot.
- **Stress** as nine boxes and the eight **trauma** conditions. Marking a
  fourth trauma warns that the character must retire; the character still
  saves.
- **Harm** at three levels (one box at level 3, two at levels 2 and 1, with
  their penalties), a four-segment **healing** clock, and the armor, heavy and
  special **armor** boxes.
- **Load**: pick light, normal or heavy, list your items with their load and
  tick what you carry. The sheet adds up the load carried and warns when it is
  over the limit (3, 5 or 6, or 5, 7 or 8 with the Mule ability).
- **Coin** (four), **stash** (forty) with the lifestyle it gives, and the
  playbook, Insight, Prowess and Resolve **xp** tracks.
- **Special abilities** from the [`forged-in-the-dark-srd`](../../content-packs/forged-in-the-dark-srd/)
  pack, or typed in as custom abilities.
- **Vice** and its purveyor, **friends and rivals**, the playbook's xp
  trigger, and notes.

On a phone the sheet has its own layout, `forged-in-the-dark.mobile.html` and
`.mobile.css`, with the same values in one column across six tabs: **Main**
(name, playbook, stress, trauma, harm, healing and armor), **Actions**,
**Abilities**, **XP** (the four tracks and the playbook's trigger), **Gear**
(load, an item card each, coin and stash) and **Notes** (alias, heritage,
background, look, vice, friends and notes).

## No playbooks

The SRD has no playbooks, so neither does the sheet. `playbook` is a text box
for the name of yours. Its special abilities come from the
[`forged-in-the-dark-srd`](../../content-packs/forged-in-the-dark-srd/) pack,
the SRD's generic abilities, or as custom abilities you type in from your book.
The sheet's load limit reads the pack's Mule (`mule`), and also a custom
ability named Mule.

## Where the numbers come from

The SRD states the load limits and Mule's, the stash lifestyle bands, retiring
at the fourth trauma, the trauma conditions, the vice types, the three armor
boxes, the three levels of harm with their penalties, and (through Vigorous) a
four-segment healing clock. It does not state these, which come from the
standard playbook sheet instead:

- **Stress 9**, and the number of harm boxes at each level (1, 2 and 2).
- **XP tracks** of 6 for each attribute and 8 for the playbook.
- **An action's cap of 4.** Character creation in the SRD caps a starting
  rating at 2; the sheet allows the full 4 dots.

## For other Forged in the Dark sheets

The engine block (actions and attributes, stress, trauma, harm, healing,
armor, load and items, coin, stash and xp) comes first in the JSON and in each
page of both layouts, under generic names. The Blades-only block (vice types,
friends and rivals and the playbook's xp trigger) is kept to its own fields and
sections. A sheet such as `wicked-ones` copies the engine block, including its
`<g-pips>` tracks and the `<g-repeat>` over `items`, with only renames.

## Licence

The Blades in the Dark SRD is published by One Seven Design under the
**Creative Commons Attribution 3.0 Unported** licence.

The credit Grimoire displays, reproduced in `attribution`, word for word:

> This work is based on Blades in the Dark (found at http://www.bladesinthedark.com/), product of One Seven Design, developed and authored by John Harper, and licensed for our use under the Creative Commons Attribution 3.0 Unported license (http://creativecommons.org/licenses/by/3.0/).

- Copied from: <https://bladesinthedark.com/node/33>, on 2026-12-13
- Licence: <https://creativecommons.org/licenses/by/3.0/>

**The SRD leaves out** the Duskwall setting, its NPCs, the artwork, the maps
and the rest of the core book, and so does this sheet. It reproduces no One
Seven Design artwork, no Blades in the Dark or One Seven Design logo, and none
of the printed playbooks' trade dress; it does not show the Forged in the Dark
logo. The licence does not allow the Blades in the Dark name in a product
title, so the sheet is called Forged in the Dark. One Seven Design does not
endorse this sheet.
