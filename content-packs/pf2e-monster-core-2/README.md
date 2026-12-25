# Pathfinder Monster Core 2

Reference content for the [`pathfinder-2e`](../../character-sheets/pathfinder-2e/) sheet, from
*Pathfinder Monster Core 2*, the second remastered bestiary. It adds to
[`pf2e-player-core`](../pf2e-player-core/), [`pf2e-player-core-2`](../pf2e-player-core-2/),
[`pf2e-gm-core`](../pf2e-gm-core/) and [`pf2e-monster-core`](../pf2e-monster-core/) and is
meant to be installed with them:

| File | Entries | What it holds |
| --- | --- | --- |
| `creature.json` | 423 | The book's creatures, with level, size, traits, AC, Hit Points, Hardness, speed, ability modifiers, Perception and senses, saves, skills, immunities, resistances and weaknesses, languages, and their Strikes, actions and spells |
| `hazard.json` | 1 | Sportlebore, the book's one hazard, with its AC, Hit Points, saves, complexity, disable, reset and routine |
| `item.json` | 2 | Flawless Celestial Shawl and Rhoka Sword, the items the book prints with its creatures |
| `spell.json` | 2 | Div Pact and Owb Pact, the rituals the book publishes |

The `creature`, `hazard` and `item` files are reference types the pack declares
itself, not ones the sheet picks from: Grimoire **1.12.0 or later** shows them,
read-only, in the Pathfinder Compendium tab. Older releases install the rest of the
pack as before. They are the types the earlier GM-side packs declare: `creature` as
[`pf2e-monster-core`](../pf2e-monster-core/), and `hazard` and `item` as
[`pf2e-gm-core`](../pf2e-gm-core/).

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
keeps Paizo's rules content as JSON, and records each item's book and licence. The
pack takes **Pathfinder Monster Core 2 only**, and only items marked ORC. Creatures
are read only from the book's own bestiary directory, `pathfinder-monster-core-2`: the
adjusted copies Foundry keeps in adventure bestiaries under the same title are not
built. The book keeps its hazard in that bestiary too, beside its creatures, so
hazards are read from `hazards` and then from `pathfinder-monster-core-2`; each book
takes only its own. Anything an entry refers to from another book stays as text.

Every Pathfinder pack is built together, in one run, from Foundry commit
`312d70f` (2026-12-14):

```bash
git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
cd pf2e && git sparse-checkout set packs/pf2e/ancestries packs/pf2e/ancestry-features \
    packs/pf2e/heritages packs/pf2e/backgrounds packs/pf2e/classes \
    packs/pf2e/class-features packs/pf2e/feats packs/pf2e/spells \
    packs/pf2e/equipment packs/pf2e/hazards packs/pf2e/pathfinder-monster-core \
    packs/pf2e/pathfinder-monster-core-2 \
    static/lang
git checkout 312d70f4b2800b9ecf99e4fafab164eb904ca72b
# then, from this repository
python3 scripts/foundry-pf2e/import_pf2e.py /path/to/pf2e
python3 scripts/build_index.py
```

The converter claims ids across every book in that run, the player books, GM Core
and Monster Core first, so none of their ids change. No entry of this book shares a
name with an earlier one, so none takes a type suffix. `--book "Pathfinder Monster
Core 2"` builds this book alone, for a look only: its ids can differ, so its output is
never committed. A checkout without `packs/pf2e/pathfinder-monster-core-2` stops the
run with an error naming the directory.

Foundry's descriptions are HTML with its own inline macros. The converter turns
them into plain paragraphs, the same way as for the other packs. A creature's
description is its public notes - the prose the book prints under its entry - with
the creature's own items folded in below, each under its name: its Strikes, its
actions, the family abilities Foundry copies onto it, and the spells and rituals it
knows. A creature with no prose is described by its level, size and traits.

### A save of 0

Foundry stores a save of 0 both for a real +0 and for a save the hazard does not
have, and nothing in its data tells the two apart. A hazard with Hit Points
therefore shows every save Foundry records, 0 included. Sportlebore, the book's one hazard, shows Fortitude 0, Reflex 0 and Will 0. Check the
book's stat block before relying on a save of 0.

## Rules text only

Paizo licenses Pathfinder's rules under ORC but keeps its world - deities, places,
planes, organisations - as Reserved Material. So the pack carries rules text only,
filtered by the same list as the other Pathfinder packs
([`reserved/pf2e.txt`](../../scripts/foundry-pf2e/reserved/pf2e.txt)):

- An entry named after the setting is left out.
- A sentence that names the setting is dropped. If it states a rule, only the
  phrase naming the setting goes. When that phrase scopes the rule and cannot go
  without changing it, the whole entry is left out.
- A creature's own prose is lore, not rules: every sentence of it that names the
  setting is dropped and the creature stays.

Before publication the generated text was read for setting names the list misses,
and these were added to it:

- the nations, cities and peoples **Minkai**, **Korvosa**, **Varisian**, the
  **Acadamae**, **Ulfen**, **Sarkorian**, **Erutaki**, **Segada** and **Medina
  Mudii'a**, and **Thassilon** with its adjective;
- the languages **Hallit**, **Vudrani** and **Thassilonian**, which are left out of
  a creature's languages, and **Taldane**, named in one creature's lore;
- the deities and demon lords **Atreia**, **Daikitsu**, **Nalinivati**, **Ragdya**,
  **Easivra**, **Nhimbaloth**, **Vyriavaxus**, **Xar-Azmak** and **Trelmarixian**;
- the **Forsaken**, the demigods the owbs serve, and four of them by name:
  **Iovett**, **Reshmit**, **Enkaar** and **Thalaphyrr**;
- the Spawn of Rovagug **Chemnosit**, **Kothogaz**, **Ulunat** and **Xotani**, and
  the two the book prints as creatures, **Volnagur** and **Sorvuth-Ka**, which are
  left out by name;
- the regions and seas **Crown of the World**, **Sightless Sea**, **Isle of
  Terror**, **Grinding Coast** and **Isles of the Empty Court**, the adjective
  **Arcadian**, the **Dead Vault** that holds Rovagug, the Jistka **Imperium** named
  on its own, and the Horsemen's titles (**Horseman of Death** and the like).

None of them changes any other Pathfinder or Starfinder pack.

**Owb Prophet** is left out by name too. Its abilities are a list of the Forsaken it
can serve, each with the spell and favored weapon that patron grants; with the
patrons' names gone the list reads as nothing, so the whole creature goes. The owb
and the caligni caller keep their lore about owb prophets.

Kept on purpose: the names H.P. Lovecraft wrote, which are public domain and not
Paizo's - Leng (Denizen of Leng), Tindalos (Hound of Tindalos), the Dreamlands,
Dagon, Nyarlathotep, Azathoth, Yog-Sothoth and the mi-go - and the names from
real-world myth, Xibalba (Maya) and Ahriman (Zoroastrian). The jotunborn sage's
"Iivlar Weaving" keeps its name, which is the ability's own: listing the term would
take the ability's rule with it. "The Fray", the jotunborn's realm, stays as
[`pf2e-player-core-2`](../pf2e-player-core-2/) keeps it. Languages such as
Aklo, Necril, Sakvroth, Jotun, Requian, Petran, Sussuran, Shadowtongue, Muan,
Talican and Alghollthu are kept as rules terms, as the earlier packs keep them, and
so is the Rhoka Sword, an item the book prints.

Twenty-two entries are left out:

| Entry | Type | Why |
| --- | --- | --- |
| Divine Warden of Pharasma | creature | Named after Pharasma, a goddess |
| Owb Prophet | creature | Its abilities are the Forsaken's patron list (above) |
| Shade (Abaddon) | creature | Named after Abaddon, a plane |
| Shade (Astral Plane) | creature | Named after the Astral Plane |
| Shade (Axis) | creature | Named after Axis, a plane |
| Shade (Boneyard) | creature | Named after the Boneyard, a plane |
| Shade (Dead Vault) | creature | Named after the Dead Vault, Rovagug's prison |
| Shade (Elysium) | creature | Named after Elysium, a plane |
| Shade (Heaven) | creature | Named after Heaven, a plane |
| Shade (Hell) | creature | Named after Hell, a plane |
| Shade (Maelstrom) | creature | Named after the Maelstrom, a plane |
| Shade (Netherworld) | creature | Named after the Netherworld, a plane |
| Shade (Nirvana) | creature | Named after Nirvana, a plane |
| Shade (Outer Rifts) | creature | Named after the Outer Rifts, a plane |
| Shade (Plane of Air) | creature | Named after the Plane of Air |
| Shade (Plane of Earth) | creature | Named after the Plane of Earth |
| Shade (Plane of Fire) | creature | Named after the Plane of Fire |
| Shade (Plane of Metal) | creature | Named after the Plane of Metal |
| Shade (Plane of Water) | creature | Named after the Plane of Water |
| Shade (Plane of Wood) | creature | Named after the Plane of Wood |
| Sorvuth-Ka | creature | A named Spawn of Rovagug |
| Volnagur | creature | A named Spawn of Rovagug |

A sentence dropped from a creature's lore can leave the next one opening on "these"
or "as a result".

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for Monster Core 2 verbatim, and Grimoire shows it wherever the content
appears. The copyright line and authors were copied from the ORC notice printed on
page 374 of *Pathfinder Monster Core 2* on 2026-12-18. Like Monster Core, it
credits its authors only, with no designers line.

- <https://paizo.com/orclicense>

Pathfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art,
logos or page images.
