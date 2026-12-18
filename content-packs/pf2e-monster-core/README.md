# Pathfinder Monster Core

Reference content for the [`pathfinder-2e`](../../character-sheets/pathfinder-2e/) sheet, from
*Pathfinder Monster Core*, the remastered bestiary. It adds to
[`pf2e-player-core`](../pf2e-player-core/), [`pf2e-player-core-2`](../pf2e-player-core-2/)
and [`pf2e-gm-core`](../pf2e-gm-core/) and is meant to be installed with them:

| File | Entries | What it holds |
| --- | --- | --- |
| `creature.json` | 489 | The book's creatures, with level, size, traits, AC, Hit Points, Hardness, speed, ability modifiers, Perception and senses, saves, skills, immunities, resistances and weaknesses, languages, and their Strikes, actions and spells |
| `item.json` | 4 | Cytillesh Toolkit, Darkening Poison, Hag Eye and Shears, the items the book prints with its creatures |
| `spell.json` | 3 | Angelic Messenger, Demonic Pact and Diabolic Pact, the rituals the book publishes |

The `creature` and `item` files are reference types the pack declares itself, not ones
the sheet picks from: Grimoire **1.12.0 or later** shows them, read-only, in the
Pathfinder Compendium tab. Older releases install the rest of the pack as before.
They are the same two types the Starfinder GM-side packs declare:
`creature` as [`sf2e-alien-core`](../sf2e-alien-core/), `item` as
[`pf2e-gm-core`](../pf2e-gm-core/).

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
keeps Paizo's rules content as JSON, and records each item's book and licence. The
pack takes **Pathfinder Monster Core only**, and only items marked ORC. Creatures are
read only from the book's own bestiary directory, `pathfinder-monster-core`: the
adjusted copies Foundry keeps in adventure bestiaries under the same title are not
built. Anything an entry refers to from another book stays as text.

Every Pathfinder pack is built together, in one run, from Foundry commit
`b750770` (2026-12-15):

```bash
git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
cd pf2e && git sparse-checkout set packs/pf2e/ancestries packs/pf2e/ancestry-features \
    packs/pf2e/heritages packs/pf2e/backgrounds packs/pf2e/classes \
    packs/pf2e/class-features packs/pf2e/feats packs/pf2e/spells \
    packs/pf2e/equipment packs/pf2e/hazards packs/pf2e/pathfinder-monster-core \
    packs/pf2e/pathfinder-monster-core-2 \
    static/lang
git checkout b750770f17eb85c2e220be2eaffdfc66ccce749b
# then, from this repository
python3 scripts/foundry-pf2e/import_pf2e.py /path/to/pf2e
python3 scripts/build_index.py
```

The converter claims ids across every book in that run, the player books and GM Core
first, so none of their ids change. Where a name is already taken, the later entry
takes its type as a suffix: Fungus Leshy, Gourd Leshy and Leaf Leshy (heritages in
the player books), Nightmare and Shadow are `fungus-leshy-creature`,
`gourd-leshy-creature`, `leaf-leshy-creature`, `nightmare-creature` and
`shadow-creature`. `--book "Pathfinder Monster Core"` builds this book alone, for a
look only: its ids can differ, so its output is never committed. A checkout without
`packs/pf2e/pathfinder-monster-core` stops the run with an error naming the directory.

Foundry's descriptions are HTML with its own inline macros. The converter turns
them into plain paragraphs, the same way as for the other packs. A creature's
description is its public notes - the prose the book prints under its entry - with
the creature's own items folded in below, each under its name: its Strikes, its
actions, the family abilities Foundry copies onto it, and the spells and rituals it
knows. A creature with no prose is described by its level, size and traits.

## Rules text only

Paizo licenses Pathfinder's rules under ORC but keeps its world - deities, places,
planes, organisations - as Reserved Material. So the pack carries rules text only,
filtered by the same list as the other Pathfinder packs
([`reserved/pf2e.txt`](../../scripts/foundry-pf2e/reserved/pf2e.txt)):

- An entry named after the setting is left out.
- A sentence that names the setting is dropped. If it states a rule, only the
  phrase naming the setting goes. When that phrase scopes the rule and cannot go
  without changing it, the whole entry is left out.

Before publication the generated text was read for setting names the list misses,
and these were added to it: the Darklands and its regions Sekamina and Orv; the
serpentfolk god Ydersius; the demon lords Haagenti, Gogunta, Pazuzu and Treerazer;
Hell's layers Avernus, Malebolge, Nessus and Phlegethon; Magdh, Ravithra and Nivi
(Rhombodazzle); the Jistka Imperium and Iblydos; the fey legend Elucredassa; the
runelords; Apollyon and Charon; and the adjectives of two terms already listed, so
"Garund" now also takes "Garundi" and "Pharasma" takes "Pharasmin". None of them
changes any other Pathfinder or Starfinder pack.

Two names are kept on purpose: "Eldest" and "Apocalypse Rider". The list is shared
with Starfinder, and [`sf2e-alien-core`](../sf2e-alien-core/) carries both, so adding
them would change that pack. Languages such as Aklo, Chthonian, Diabolic, Empyrean,
Sakvroth, Iruxi, Amurrun and Alghollthu are kept as rules terms, as the player packs
keep them, and so are the Universe, the Elemental Planes, the Ethereal Plane and the
River of Souls, which the player books use as rules terms.

Four entries are left out:

| Entry | Type | Why |
| --- | --- | --- |
| Greater Hell Hound | creature | Named after Hell |
| Hell Hound | creature | Named after Hell |
| Treerazer | creature | Named after Treerazer, a demon lord |
| Blackaxe | item | Treerazer's artifact; its rule names Treerazer |

A creature's own prose is lore, not rules: its rules are its stat block. Every
sentence of that prose naming the setting is dropped and the creature stays, so a lore
sentence that happens to carry a number or the word "choose" no longer costs the pack
the creature. That kept lore added two more terms, the tengu's nation **Kwanlai** and
**Tian** (of Tian Xia), neither of which any other pack uses. A review of the kept
lore added **Azlanti**, **Earthfall**, the **Dominion of the Black**, the **Old
Mother**, the **Followers of Fate** and Heaven's **Garden**; none changes another pack.

Still in the text, on purpose or for want of a safe term: "Eldest" and "Apocalypse
Rider" (above); "the Quest for Sky" (Hryngar Bombardier), which
[`sf2e-galactic-ancestries`](../sf2e-galactic-ancestries/) also carries; a bare "the
Dominion" (Jah-Tohl), since Starfinder uses the word in ability names; and Vordine's
"Trident of Dis" Strike, which is the ability's own name. A sentence dropped from a
creature's lore can leave the next one opening on "these" or "as a result".

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for Monster Core verbatim, and Grimoire shows it wherever the content
appears. The copyright line and authors were copied from the ORC notice printed on
page 372 of *Pathfinder Monster Core* on 2026-12-18. Like the player books, Monster
Core credits its authors only, with no designers line.

- <https://paizo.com/orclicense>

Pathfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art,
logos or page images.
