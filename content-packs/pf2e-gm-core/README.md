# Pathfinder GM Core

Reference content for the [`pathfinder-2e`](../../character-sheets/pathfinder-2e/) sheet, from
*Pathfinder GM Core*, the remastered Game Master's book. It adds to
[`pf2e-player-core`](../pf2e-player-core/) and
[`pf2e-player-core-2`](../pf2e-player-core-2/) and is meant to be installed with them:

| File | Entries | What it holds |
| --- | --- | --- |
| `item.json` | 750 | Magic and alchemical items, worn and held items, runes, staves and wands, armor, shields, weapons, ammunition, and treasure (coins, art objects and gems), with level, price, Bulk, traits and usage |
| `hazard.json` | 31 | Traps, environmental and haunt hazards: level, complexity, stealth and disable, AC, saves, Hardness and HP, routine and reset |
| `spell.json` | 1 | Hidden Mind, the one spell the book publishes |

The `item` and `hazard` files are reference types the pack declares itself, not ones
the sheet picks from: Grimoire **1.12.0 or later** shows them, read-only, in the
Pathfinder Compendium tab. Older releases install the rest of the pack as before.
They are the same two types the Starfinder GM-side pack declares.

The book's vehicles, GM actions and effects are not here: the sheet has no type for
them.

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
keeps Paizo's rules content as JSON, and records each item's book and licence. The
pack takes **Pathfinder GM Core only**, and only items marked ORC. Anything it refers
to from another book stays as text: the Traveler's Any-Tool becomes "a tool listed in
the gear from Player Core", and that gear is in the player packs, not here.

Every Pathfinder pack is built together, in one run, from Foundry commit
`b750770` (2026-12-15):

```bash
git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
cd pf2e && git sparse-checkout set packs/pf2e/ancestries packs/pf2e/ancestry-features \
    packs/pf2e/heritages packs/pf2e/backgrounds packs/pf2e/classes \
    packs/pf2e/class-features packs/pf2e/feats packs/pf2e/spells \
    packs/pf2e/equipment packs/pf2e/hazards static/lang
git checkout b750770f17eb85c2e220be2eaffdfc66ccce749b
# then, from this repository
python3 scripts/foundry-pf2e/import_pf2e.py /path/to/pf2e
python3 scripts/build_index.py
```

The converter claims ids across every book in that run, the player books first, so
neither player pack's ids change. Where a name is already taken, the later entry
takes its type as a suffix: GM Core's Invisibility potion is `invisibility-item`,
because Player Core's Invisibility spell has `invisibility`. `--book "Pathfinder GM
Core"` builds this book alone, for a look only: its ids can differ, so its output is
never committed. A checkout without `packs/pf2e/equipment` or `packs/pf2e/hazards`
stops the run with an error naming the directory.

Foundry's descriptions are HTML with its own inline macros. The converter turns
them into plain paragraphs, the same way as for the player packs.

## Rules text only

Paizo licenses Pathfinder's rules under ORC but keeps its world - deities, places,
planes, organisations - as Reserved Material. Named relics, artifacts and items tied
to a deity are part of it. So the pack carries rules text only, filtered by the same
list as the player packs
([`reserved/pf2e.txt`](../../scripts/foundry-pf2e/reserved/pf2e.txt)):

- An entry named after the setting is left out.
- A sentence that names the setting is dropped. If it states a rule, only the
  phrase naming the setting goes. When that phrase scopes the rule and cannot go
  without changing it, the whole entry is left out.

Eight entries are left out:

| Entry | Type | Why |
| --- | --- | --- |
| Divine art piece created by Shelyn | item | Named after Shelyn |
| Forgefather's Seal | item | Torag's artifact |
| Mirror of Sorshen | item | Named after Sorshen, a runelord |
| Shot of the First Vault | item | Named after Abadar's First Vault |
| Tankard owned by Cayden Cailean | item | Named after Cayden Cailean |
| Forge Warden | item | Its rule names Torag |
| Serithtial | item | Its rule names Iomedae |
| Armageddon Orb | hazard | Its rule names Asmodeus |

Before publication the generated text was read for setting names the list misses.
Four were added to it: Sorshen, the First Vault and Forgefather's Seal, which leave
out the three artifacts above, and Gozren, which takes the colour sentence "This
item looks like a normal trident carved with Gozren motifs" out of the Trident of
Lightning. The seal is listed in full, not as "Forgefather", which would also take
Starfinder's Teachings of the Forgefather feat. None of the four changes either
player pack or any Starfinder pack. The Philosopher's Extractor, an artifact named
for no one, is kept. Languages such as Chthonian, Diabolic and Empyrean are kept as
rules terms, as the player packs keep them.

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for GM Core verbatim, and Grimoire shows it wherever the content
appears. The copyright line, designers and authors were copied from the ORC
notice printed on page 335 of *Pathfinder GM Core* on 2026-12-17. Unlike the
player books, GM Core credits its designers (Logan Bonner and Mark Seifter) as
well as its authors.

- <https://paizo.com/orclicense>

Pathfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art,
logos or page images.
