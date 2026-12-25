# Pathfinder 2e

A character sheet for **Pathfinder Second Edition**, with a custom HTML layout.

## What it covers

Four pages: **Character**, **Feats & Features**, **Spells** and **Gear & Notes**.

- **Proficiency ranks** that add your level only once you are trained - which
  is the thing most sheets get wrong. An untrained check stays flat as you
  level; a trained one scales.
- **Six attribute modifiers** (not scores), **Perception**, the **three saves**,
  **class DC** and **armor class**, each with its rank
- **The sixteen skills**, each with an untrained / trained / expert / master /
  legendary dropdown and its modifier worked out, plus two Lore skills
- **Hit points**, dying as boxes, wounded, doomed and hero points
- **Spellcasting**: spell DC and attack, spell slots by rank as boxes to tick,
  cantrips and focus points
- **Feats**, **class and ancestry features** and **spells** as lists whose rows
  open to their full text
- Strikes, conditions, equipment with **bulk** against a `5 + Strength` limit and
  a count of invested items, coins and notes

On a phone the sheet has its own layout, `pathfinder-2e.mobile.html` and
`.mobile.css`, with the same content in one column across eight tabs:
**Main** (hit points, dying, wounded and doomed, hero points, armor class,
Perception, saves, attribute modifiers and conditions - what a turn reaches
for), **Skills** (every skill with its rank, then the two Lores), **Combat**
(strikes, class DC and speed, then armor details and proficiencies),
**Feats**, **Spells** (DC, attack, slots and focus points, then tradition and
caster level), **Gear**, **Bio** (name, ancestry, class and the rest, level and
XP) and **Notes**.

## With the Pathfinder Player Core pack

Install the [`pf2e-player-core`](../../content-packs/pf2e-player-core/) pack and
picks fill the sheet in:

| Pick | What it does |
| --- | --- |
| Ancestry | Adds its ancestry features; sets size, speed, senses and languages, and its hit points |
| Heritage | Warns if it belongs to a different ancestry |
| Background | Trains its skill (or asks which, where there is a choice); adds its skill feat; fills in its Lore |
| Class | Trains its skills and asks for the rest; adds its level 1 features; sets Perception, saves, armor proficiency, key attribute, hit points a level and spellcasting |

Maximum hit points are the ancestry's hit points plus, for every level, the
class's hit points plus your Constitution modifier. A caster's spell slots follow
the full-caster table: two of a new rank when you first reach it, three from the
next level, and one 10th-rank slot at 19th.

**Every value can be set by hand.** A value filled in from a pick shows a link
marker; type over it and it is yours, and the marker resets it. Nothing needs the
pack - with no content installed, every field is a plain field and every list
takes custom entries. Attribute boosts are yours to apply: the sheet records the
resulting modifiers, and warns if one is above +4 at 1st level.

Ability fields hold **modifiers**, not scores, which is how PF2e character
sheets are normally filled in.

## Creating and levelling up

A new character opens at level 0 on **Create your character**, a paged window.
It asks, in order, for:

1. ancestry and heritage (only that ancestry's and versatile heritages);
2. background;
3. class and key attribute;
4. attribute boosts: the ancestry's (or two free boosts and no flaw), the
   background's, the class's and four free ones;
5. extra trained skills for Intelligence;
6. a 1st-level ancestry feat and class feat;
7. cantrips and 1st-rank spells, for a spellcaster.

Confirming the window picks the entries, so each one's grants run as if you
had picked it by hand. It also sets the attributes, sets level 1 and
starting Hit Points. Put the window off, and it opens again next time.
Characters made before this version keep their level and never see it.

The buttons along the top are the table actions:

- **Rest** (Hit Points by Constitution × level, spell slots and Focus Points
  back, doomed down by 1);
- **Refocus**;
- **Hero Point** up and down;
- **Treat wounds**;
- **Recover from dying** (it asks first);
- **Level up**.

Level up asks for Hit Points, with the class's average offered, then only
what the new level brings by the class's progression: four boosts, a skill
increase, class, skill, general and ancestry feats, and spells up to the new
highest rank. It also grants that level's class features. A boost to an
attribute already at +4 ticks its *partial boost* box, and the second such
boost raises it.

The creator, level-up and actions need Grimoire 1.12.0 or later.

## Rules checker

The sheet warns, without blocking, when the character breaks a rule the packs
give it enough data to check:

- **Attribute boosts**: at 1st to 4th level, the six modifiers must add up to
  what the ancestry, background, class and free boosts give (Attribute Total
  against Boosts Expected); an ancestry-boosted attribute must be at least +1,
  a flawed one at most +3 at 1st level, and the key attribute at least +1.
  *Ancestry Boosts* switches to the two-free-boosts option, and the *partial
  boost* boxes track a boost spent on an attribute already at +4.
- **Feats**: a feat above your level, an unmet attribute, skill-rank or feat
  prerequisite, or more class, ancestry, skill or general feats than the
  class's progression allows. Freeform feats are not checked.
- **Spells**: a spell above your highest rank, a spell off your tradition's
  list (focus spells excepted), or a tradition that is not your class's.
- **Proficiencies**: armor or an equipped weapon your class is untrained in, a
  skill your class or background trains that is missing, and master or
  legendary skills before 7th or 15th level.
- **Bulk and investment**: encumbered past `5 + Strength`, an error past
  `10 + Strength`, and more than 10 invested items. *Gear* holds catalog items,
  whose Bulk counts with their quantity.
- **Key attribute**: one the class does not offer.

The checks that read pack data need a pack built with it; with an older pack
they stay quiet. The formulas are written by `scripts/build_pf2e_sf2e_checker.py`.

## Licence

Pathfinder Second Edition's rules are available under the **ORC License**.

The credit Grimoire displays, reproduced in `attribution`:

> This product is based on the Pathfinder Second Edition rules, published by
> Paizo Inc. under the ORC License. Pathfinder is a trademark of Paizo Inc.
> See https://paizo.com/orclicense.

- Licence: <https://paizo.com/orclicense>

This sheet reproduces the structure of a character, not the text of the rules,
and includes no artwork. The rules text is in the pack, which carries Paizo's full
ORC attribution for Player Core.
