# Starfinder Player Core

Content for the [`starfinder-2e`](../../character-sheets/starfinder-2e/) sheet, from
*Starfinder Player Core* - the core rulebook:

| File | Entries | What it holds |
| --- | --- | --- |
| `ancestry.json` | 10 | Hit points, size, speed, boosts and flaw, languages, senses |
| `heritage.json` | 41 | Heritages, with the ancestry each belongs to ("Versatile" for those that belong to none) |
| `background.json` | 34 | Boosts, trained skills, lore and skill feat |
| `class.json` | 6 | HP a level, key attribute, starting proficiencies, trained and additional skills, spellcasting, level 1 features - Envoy, Mystic, Operative, Solarian, Soldier and Witchwarper |
| `feature.json` | 123 | Class features by level, and ancestry features |
| `feat.json` | 533 | Ancestry, class, general and skill feats, with actions, traits and prerequisites |
| `spell.json` | 153 | Spells and cantrips (rank 0), with traditions, casting, range, area, defense and heightening |

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
also carries Paizo's Starfinder Second Edition rules content as JSON, recording each
item's book and licence. The pack takes **Starfinder Player Core only**, and only items
marked ORC. It was built at Foundry commit `6b1bc5fd06080261a9ace4ab31307a9173a65f33`.

```bash
git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
cd pf2e && git checkout 6b1bc5fd06080261a9ace4ab31307a9173a65f33
git sparse-checkout set packs/sf2e/ancestries packs/sf2e/ancestry-features \
    packs/sf2e/heritages packs/sf2e/backgrounds packs/sf2e/classes \
    packs/sf2e/class-features packs/sf2e/feats packs/sf2e/spells
# then, from this repository
python3 scripts/foundry-pf2e/import_pf2e.py /path/to/pf2e --system sf2e
python3 scripts/build_index.py
```

That one run writes **both** Starfinder packs, [`sf2e-player-core`](../sf2e-player-core/)
and [`sf2e-tech-core`](../sf2e-tech-core/), from one shared id namespace, so an id can
never appear in both; `scripts/build_index.py` checks that and fails the build if one
ever does. Without `--system sf2e` the same converter rebuilds
[`pf2e-player-core`](../pf2e-player-core/).

Foundry's descriptions are HTML with its own inline macros. The importer turns
them into plain paragraphs: `@Damage[6d6[fire]]` becomes "6d6 fire",
`@Check[reflex|dc:20|basic]` becomes "DC 20 basic Reflex", and links to Foundry's
own rules pages are dropped.

## Rules text only

Paizo licenses Starfinder's rules under ORC but keeps its world - planets, factions,
deities, the Drift - as Reserved Material. So the pack carries rules text only:

- An ancestry's or class's description is a summary of what it gives (hit points,
  boosts, languages, starting proficiencies), not the book's colour text.
- A background, heritage, feature or feat loses the colour sentences it opens with.
  The trim stops at the first sentence that states a rule, so a rule is never cut;
  some colour sharing a sentence with a rule survives.
- Any sentence, list item, table row or section naming the setting is dropped, and
  any entry named after a reserved term is left out entirely. The terms live in
  [`scripts/foundry-pf2e/reserved/sf2e.txt`](../../scripts/foundry-pf2e/reserved/sf2e.txt),
  seeded from the Reserved Material notices of the two books and from setting terms
  in Foundry's data at the commit above.

Left out by name (a name matching a reserved term):

| Entry | Kind | Term |
| --- | --- | --- |
| Golarion Survivor Human | heritage | Golarion |
| Akitonian Kasatha | heritage | Akitonian |
| Swarm Exile Shirren | heritage | Swarm |
| Akitonian Ysoki | heritage | Akitonian |
| Gap Influenced | feature | Gap |
| Drift-Touched | feat | Drift |
| Triune's Chosen | feat | Triune |
| Drift Blink | feat | Drift |
| Frequent Drifter | feat | Drifter |
| Drift Strike | feat | Drift |
| Drift Hop | feat | Drift |
| Revitalized by the Drift | feat | Drift |
| Swarm Evolution | feat | Swarm |
| Damoritosh's Claw | feat | Damoritosh |
| Damoritosh's Grip | feat | Damoritosh |
| Forge Drift Beacon | spell | Drift |

Three entries were kept even though a field named the setting, and lost that field
instead: the Ysoki's languages are Common and Ysoki, without *Akitonian*; the
Spacefarer background keeps no lore, where the book gives it *Drift Lore*; Starfinder
Field Agent Dedication keeps its "trained in Society" prerequisite but not "member of
the Starfinder Society". And where a sentence naming the Swarm states a rule, that
sentence goes too even though the entry stays: the Defiant Shirren heritage keeps its
benefit and its Rebellious Defiance action without naming the Swarm, and Scatter
Thoughts keeps its rule without the Swarm lead-in.

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for *Starfinder Player Core* verbatim, and Grimoire shows it wherever the
content appears.

- <https://paizo.com/orclicense>

Starfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art,
logos or page images.
