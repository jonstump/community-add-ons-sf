# Starfinder GM Core

Content for the [`starfinder-2e`](../../character-sheets/starfinder-2e/) sheet, from
*Starfinder GM Core* - the GM-facing core rulebook: its gear, feats, two ancestries
and the system's hazards. It is meant to be installed with
[`sf2e-player-core`](../sf2e-player-core/), [`sf2e-tech-core`](../sf2e-tech-core/) and
[`sf2e-galactic-ancestries`](../sf2e-galactic-ancestries/):

| File | Entries | What it holds |
| --- | --- | --- |
| `ancestry.json` | 2 | Gnarefuroid and Nuar: hit points, size, speed, boosts and flaw, languages, senses |
| `heritage.json` | 10 | Heritages of those two ancestries |
| `feature.json` | 3 | Ancestry features |
| `feat.json` | 82 | General, skill and ancestry feats, with actions, traits and prerequisites |
| `item.json` | 96 | Weapons, armor, gear, consumables and magic items, with price, Bulk, traits and usage |
| `hazard.json` | 4 | Collapsing Structure, Quaking Footfalls, Terrible Roar and Writhing Tentacles, with disable, reset and routine. None has AC, Hit Points or saves; Foundry's placeholder stats are left blank |

The book has no classes, backgrounds or spells, so this pack holds six content files.

The `item` and `hazard` types are this pack's own, declared in its `_meta.json` under
`content_types`. Grimoire shows them, read-only, in the Starfinder **Compendium** tab
on **1.12.0 or later**. Older Grimoire ignores the key and stores the entries as
written, so adding them to a published pack is safe.

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
also carries Paizo's Starfinder Second Edition rules content as JSON, recording each
item's book and licence. Foundry records no "Starfinder GM Core" title: the GM Core's
gear, feats, ancestries, heritages and ancestry features sit under **Starfinder
Absalom Station** - the Pact Worlds location the book's chapter centres on - and the
system's only ORC hazards sit under **Starfinder Alien Core** in its bestiary. So the
pack is built from both titles in one run, and only from items marked ORC. It was built
at Foundry commit `6b1bc5fd06080261a9ace4ab31307a9173a65f33`.

```bash
git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
cd pf2e && git checkout 6b1bc5fd06080261a9ace4ab31307a9173a65f33
git sparse-checkout set packs/sf2e/ancestries packs/sf2e/ancestry-features \
    packs/sf2e/heritages packs/sf2e/backgrounds packs/sf2e/classes \
    packs/sf2e/class-features packs/sf2e/feats packs/sf2e/spells \
    packs/sf2e/equipment packs/sf2e/alien-core-bestiary
# then, from this repository
python3 scripts/foundry-pf2e/import_pf2e.py /path/to/pf2e --system sf2e
python3 scripts/build_index.py
```

That one run writes **all four** Starfinder packs, [`sf2e-player-core`](../sf2e-player-core/),
[`sf2e-tech-core`](../sf2e-tech-core/), [`sf2e-galactic-ancestries`](../sf2e-galactic-ancestries/)
and this one, from one shared id namespace, so they never reuse each other's ids. The
three player packs gain an `item.json` of their own gear in the same run. Without
`--system sf2e` the same converter rebuilds [`pf2e-player-core`](../pf2e-player-core/).

The converter claims ids across the books in that run, the three player books first, so
their ids never move. Where a name is already taken, the later entry takes its type as
a suffix. This pack's two source titles are merged per kind, in book order, so
Absalom Station's gear and feats and Alien Core's hazards all land here.

Foundry's descriptions are HTML with its own inline macros. The importer turns them
into plain paragraphs: `@Damage[6d6[fire]]` becomes "6d6 fire",
`@Check[reflex|dc:20|basic]` becomes "DC 20 basic Reflex", an action macro becomes the
action's name, a roll formula is said in words, a link reads as its own label or the
item or creature it names, and a bare link to Foundry's own rules pages or effect
items is dropped.

The `attribution` in `_meta.json` is the book's own ORC notice, copied word for word
from the ORC notice printed on page 262 of the owner's copy of *Starfinder GM Core*
on 2026-12-13, with its copyright line and authors list.

## Rules text only

Paizo licenses Starfinder's rules under ORC but keeps its world - planets, factions,
deities, the Drift - as Reserved Material. So the pack carries rules text only:

- An ancestry's description is a summary of what it gives (hit points, boosts,
  languages, starting proficiencies), not the book's colour text.
- A heritage, feature, feat or item loses the colour sentences it opens with. The trim
  stops at the first sentence that states a rule, so a rule is never cut; some colour
  sharing a sentence with a rule survives.
- Any sentence, list item, table row or section naming the setting is dropped, and any
  entry named after a reserved term is left out entirely. The terms live in
  [`scripts/foundry-pf2e/reserved/`](../../scripts/foundry-pf2e/reserved/): Starfinder
  uses `sf2e.txt` and `pf2e.txt` together, since the two games share planes and an
  afterlife.
- A sentence that states a rule keeps its rule. Only the phrase naming the setting
  goes: an example in brackets, a "such as" tail, one of two conditions, a last item in
  a list. When the phrase scopes the rule and cannot go without changing it, the whole
  entry is left out and listed below. So is an entry that loses every sentence of its
  rule, with nothing left but colour.

The denylist was seeded from the earlier books, so it did not yet know this book's
setting names. A read of the generated text added them to `sf2e.txt`: the planet
**Daimalko** whose wastelands the colossi roam, its skyscraper-sized beasts the
**kyokor**, and the faction whose recon squads field the numbing beam technology, the
**Stewards**. Every one of them is absent from the three player books, so all three
regenerate byte-identical.

Left out by name (a name matching a reserved term):

| Entry | Kind | Term |
| --- | --- | --- |
| Swarm Acid Splice (Advanced) | item | Swarm |
| Swarm Acid Splice (Commercial) | item | Swarm |
| Swarm Acid Splice (Elite) | item | Swarm |
| Swarm Acid Splice (Superior) | item | Swarm |
| Swarm Acid Splice (Tactical) | item | Swarm |
| Swarm Acid Splice (Ultimate) | item | Swarm |
| Swarm Adrenal Splice (Advanced) | item | Swarm |
| Swarm Adrenal Splice (Commercial) | item | Swarm |
| Swarm Adrenal Splice (Tactical) | item | Swarm |
| Swarm Sensory Splice | item | Swarm |

Left out because a sentence that states its rule names the setting and the rule cannot be kept without it:

| Entry | Kind | Term in the rule |
| --- | --- | --- |
| Numbing Beam Pistol | item | Stewards |
| Pact Observer Armor | item | Stewards |

Kept on purpose: the ancestry names **Gnarefuroid** and **Nuar**, as `sf2e-player-core`
keeps its own; and *infosphere*, used as a common noun.

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for *Starfinder GM Core* verbatim, and Grimoire shows it wherever the
content appears.

- <https://paizo.com/orclicense>

Starfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art, logos
or page images.