# Pathfinder Player Core 2

Content for the [`pathfinder-2e`](../../character-sheets/pathfinder-2e/) sheet, from
*Pathfinder Player Core 2* - the second remastered core rulebook. It adds to
[`pf2e-player-core`](../pf2e-player-core/) and is meant to be installed with it:

| File | Entries | What it holds |
| --- | --- | --- |
| `ancestry.json` | 8 | Catfolk, Hobgoblin, Kholo, Kobold, Lizardfolk, Ratfolk, Tengu and Tripkee: hit points, size, speed, boosts and flaw, languages, senses |
| `heritage.json` | 56 | Heritages, with the ancestry each belongs to ("Versatile" for Dhampir, Dragonblood and Duskwalker, which belong to none) |
| `background.json` | 23 | Boosts, trained skills, lore and skill feat |
| `class.json` | 8 | Alchemist, Barbarian, Champion, Investigator, Monk, Oracle, Sorcerer and Swashbuckler: HP a level, key attribute, starting proficiencies, trained and additional skills, spell tradition, level 1 features |
| `feature.json` | 185 | Class features by level, and ancestry features |
| `feat.json` | 967 | Ancestry, class, archetype, general and skill feats, with actions, traits and prerequisites |
| `spell.json` | 169 | Spells, focus spells and cantrips (rank 0), with traditions, casting, range, area, defense and heightening |
| `item.json` | 283 | Weapons, armor, shields, gear, ammunition and consumables (alchemical items, among them), with level, price, Bulk, traits and usage |

The Oracle and the Champion cast divine spells. A Sorcerer's tradition comes from
their bloodline, so the sheet leaves it for the player to pick.

The `item` file is a reference type the pack declares itself, not one the sheet
picks from: Grimoire **1.12.0 or later** shows it, read-only, in the Pathfinder
Compendium tab. Older releases install the rest of the pack as before.

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
keeps Paizo's rules content as JSON, and records each item's book and licence. The
pack takes **Pathfinder Player Core 2 only**, and only items marked ORC. Anything it
refers to from another book stays as text: Focused Fascination lists Player Core's
Fascinating Performance as its prerequisite, and that feat is in `pf2e-player-core`,
not here.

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

The converter claims ids across both books in that run, Player Core first, so
Player Core keeps every id it had. Where a name is already taken, the later entry
takes its type as a suffix: Player Core 2's Reactive Strike feat is
`reactive-strike-feat`, because Player Core's Reactive Strike class feature has
`reactive-strike`. `--book "Pathfinder Player Core 2"` builds this book alone, for
a look only: its ids can differ, so its output is never committed.

Foundry's descriptions are HTML with its own inline macros. The converter turns
them into plain paragraphs, the same way as for `pf2e-player-core`.

Where Foundry keeps rules text in its language files and writes only
`@Localize[key]` into a description (Spell Repertoire's per-class paragraphs),
the converter reads the text from `static/lang/en.json` and `re-en.json`.

## Rules text only

Paizo licenses Pathfinder's rules under ORC but keeps its world - deities, places,
planes, organisations - as Reserved Material. So the pack carries rules text only,
filtered by the same list as `pf2e-player-core`
([`reserved/pf2e.txt`](../../scripts/foundry-pf2e/reserved/pf2e.txt)):

- An ancestry's or class's description is a summary of what it gives, not the
  book's colour text.
- A background, heritage, feature or feat loses the colour sentences it opens with.
  The trim stops at the first sentence that states a rule, so a rule is never cut.
- A sentence that names the setting is dropped. If it states a rule, only the
  phrase naming the setting goes. When that phrase scopes the rule and cannot go
  without changing it, the whole entry is left out.

Four entries are left out:

| Entry | Type | Why |
| --- | --- | --- |
| Boneyard's Call | feat | Named after the Boneyard |
| Duskwalker Lore | feat | Its rule names the Boneyard |
| Stormtossed Tengu | heritage | Its rule names Hei Feng |
| Astral Projection | spell | Its rule names the Astral Plane |

Before publication the generated text was read for setting names the list misses.
The one found, the Outer Sphere, was added to the list: it takes a colour sentence
and the phrase "that hails from the Outer Sphere" out of Summon Lesser Servitor, and
changes nothing in `pf2e-player-core`. Languages (Aklo, Amurrun, Boggard, Iruxi,
Necril, Requian) are kept as rules options, as Player Core keeps Jotun, Petran and
Sakvroth. So are ancestry names, and the Ethereal Plane, a plane other open rules
use too, whose sentences here state rules.

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for Player Core 2 verbatim, and Grimoire shows it wherever the content
appears. The copyright line and authors were copied from the ORC notice printed in
*Pathfinder Player Core 2* on 2026-12-13. The book credits authors only, with no
designers line.

- <https://paizo.com/orclicense>

Pathfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art,
logos or page images.
