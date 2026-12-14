# Starfinder Galactic Ancestries

Content for the [`starfinder-2e`](../../character-sheets/starfinder-2e/) sheet, from
*Starfinder Galactic Ancestries* - the compendium of new playable ancestries, their
heritages and ancestry feats. It is meant to be installed with
[`sf2e-player-core`](../sf2e-player-core/) and [`sf2e-tech-core`](../sf2e-tech-core/):

| File | Entries | What it holds |
| --- | --- | --- |
| `ancestry.json` | 28 | Hit points, size, speed, boosts and flaw, languages, senses |
| `heritage.json` | 159 | Heritages, with the ancestry each belongs to ("Versatile" for those that belong to none) |
| `feature.json` | 28 | Ancestry features |
| `feat.json` | 748 | Ancestry, general and skill feats, with actions, traits and prerequisites |

The book has no classes, backgrounds or spells, so this pack holds four content
files and not seven.

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
also carries Paizo's Starfinder Second Edition rules content as JSON, recording each
item's book and licence. The pack takes **Starfinder Galactic Ancestries only**, and
only items marked ORC. It was built at Foundry commit
`6b1bc5fd06080261a9ace4ab31307a9173a65f33`.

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

That one run writes **all three** Starfinder packs, [`sf2e-player-core`](../sf2e-player-core/),
[`sf2e-tech-core`](../sf2e-tech-core/) and this one, from one shared id namespace, so
the three never reuse each other's ids. Without `--system sf2e` the same converter
rebuilds [`pf2e-player-core`](../pf2e-player-core/).

The converter claims ids across the three books in that run, the two core books
first, so their ids never move. Where a name is already taken, the later entry takes
its type as a suffix: this book's Prehensile Tail ancestry feature is
`prehensile-tail-feature`, because Player Core's Prehensile Tail feat has
`prehensile-tail`. `--book "Starfinder Galactic Ancestries"` builds this book alone,
for a look only: its ids can differ, so its output is never committed.

Foundry's descriptions are HTML with its own inline macros. The importer turns them
into plain paragraphs: `@Damage[6d6[fire]]` becomes "6d6 fire",
`@Check[reflex|dc:20|basic]` becomes "DC 20 basic Reflex", an action macro becomes the
action's name, a roll formula is said in words, a link reads as its own label or the
item or creature it names, and a bare link to Foundry's own rules pages or effect
items is dropped.

The `attribution` in `_meta.json` is the book's own ORC notice, copied word for word
from the ORC notice printed in the owner's copy of *Starfinder Galactic Ancestries*
on 2026-12-13, with its copyright line and authors list.

## Rules text only

Paizo licenses Starfinder's rules under ORC but keeps its world - planets, factions,
deities, the Drift - as Reserved Material. So the pack carries rules text only:

- An ancestry's description is a summary of what it gives (hit points, boosts,
  languages, starting proficiencies), not the book's colour text.
- A heritage, feature or feat loses the colour sentences it opens with. The trim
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
  rule, with nothing left but colour. A kept entry with an empty description stops the
  build.

The denylist was seeded from the two core books, so it did not yet know this book's
setting names. A read of the generated text added them to `sf2e.txt`: the planets and
places **Apostae**, **Izalraan**, **Nchak**, **Rodnarth**, **Triaxus** (and **Triaxian**),
**Sovyrian**, **Krethiskar**, **Oeddertchonk**, **Hibb**, **Pabaq**, **Vaaranas**,
**Vesk Prime**, **Tabrid Minor**, **Gadrath**, **Jonid**, **Hryngar**, **Proudhome** and
**Maratan**; the peoples, cultures and factions **Szandite**, **Reivolan**, **Vorlathi**,
**Ksarik**, **Hylki**, **Patagi**, **Quoia**, **Damai**, **Enhoitra**, **Bumalla**,
**Gengen**, **Ivairan**, **Zabanii**, **Ukara**, **Vali**, **Asanan**, **Azrinaran**,
**Roavisha**, **Volosian**, **Suskillon**, **Marixan**, **Doyenate** and **Aurum
Authority**; and the deities **Yaraesa**, **Kadrical** and **Hylax**, with the eldritch
godling **the Newborn**. Every one of them is absent from the two core books, so both
regenerate byte-identical.

Left out by name (a name matching a reserved term):

| Entry | Kind | Term |
| --- | --- | --- |
| Aurum Authority | feat | Aurum Authority |
| Chosen of Nchak | feat | Nchak |
| Close the Gap | feat | Gap |
| Gift of Gadrathar | feat | Gadrathar |
| In Hylax's Name | feat | Hylax |
| Izalraan Gatherer's Lore | feat | Izalraan |
| Izalraan Hunter's Shot | feat | Izalraan |
| Izalraan Leader's Ingenuity | feat | Izalraan |
| Maratan Athlete | feat | Maratan |
| Meyel's Tailspin | feat | Meyel |
| Newborn Incarnate | feat | Newborn |
| One with the Newborn | feat | Newborn |
| Proudhome Puff | feat | Proudhome |
| Recite Gap History | feat | Gap |
| Rodnarth Survivor | feat | Rodnarth |
| Swarm Tactician | feat | Swarm |
| Torag's Protection | feat | Torag |
| Veskarium Logistics Specialist | feat | Veskarium |
| Volosian Spit | feat | Volosian |
| Warblood of Damoritosh | feat | Damoritosh |
| Yaraesa's Antennae | feat | Yaraesa |
| Apostae Delver Orc | heritage | Apostae |
| Asanan Elf | heritage | Asanan |
| Azrinaran Elf | heritage | Azrinaran |
| Bumalla Worlanisi | heritage | Bumalla |
| Damai Human | heritage | Damai |
| Deep Space Hryngar | heritage | Hryngar |
| Drift Delver Gnome | heritage | Drift |
| Enhoitra Maraquoi | heritage | Enhoitra |
| Gap-Touched | heritage | Gap |
| Gengen Osharu | heritage | Gengen |
| Ha Quoia Maraquoi | heritage | Quoia |
| Hylaxian Diplomat Trox | heritage | Hylaxian |
| Hylki Human | heritage | Hylki |
| Ivairan Elf | heritage | Ivairan |
| Izalraan Izalguun | heritage | Izalraan |
| Krethiskar Cutoff Shirren | heritage | Krethiskar |
| Ksarik Leshy | heritage | Ksarik |
| Marixan Warhawk Orc | heritage | Marixan |
| Nchaki Attendant Shirren | heritage | Nchaki |
| Newborn Ryphorian | heritage | Newborn |
| Patagi Maraquoi | heritage | Patagi |
| Proudhome Pahtra | heritage | Proudhome |
| Roavisha Maraquoi | heritage | Roavisha |
| Sovyrian Elf | heritage | Sovyrian |
| Suskillon Cutoff Shirren | heritage | Suskillon |
| Ukara Ryphorian | heritage | Ukara |
| Vali Maraquoi | heritage | Vali |
| Vorlathi Worlanisi | heritage | Vorlathi |
| Zabanii Po Talphi | heritage | Zabanii |

Left out because a sentence that states its rule names the setting and the rule cannot be kept without it:

| Entry | Kind | Term in the rule |
| --- | --- | --- |
| Anti-Theist Resistance | feat | Kadrical |
| Cave Legs | feat | Nchak |
| Dwarven Honor | feat | Hryngar |
| Fading Presence | feat | Gap |
| Road Roller | feat | Hibb |
| Used to It | feat | Rodnarth |
| Voracious Bite | feat | Suskillon |
| Ancient Izalguun | heritage | Gap |
| Shiny Skittermander | heritage | Oeddertchonk |

Left out by requirement - an entry that requires one left out above goes with it:

| Entry | Kind | Requires |
| --- | --- | --- |
| Absolute Unit | feat | Proudhome Pahtra |
| Adaptive Resistance | feat | Ksarik Leshy |
| Ancient Izalguun Engineering | feat | Ancient Izalguun |
| Convergent Ablation | feat | Newborn Ryphorian |
| Cyber Storage | feat | Ha Quoia Maraquoi |
| Gentle Boost | feat | Hylki Human |
| Glide | feat | Patagi Maraquoi |
| Glitter Cloud | feat | Shiny Skittermander |
| Glitter Everywhere | feat | Shiny Skittermander |
| Hardened in the Vault | feat | Vorlathi Worlanisi |
| Hey, Buddy | feat | Damai Human |
| Learned From the Tunnels | feat | Apostae Delver Orc |
| Passive Income | feat | Deep Space Hryngar |
| Protection of the Past | feat | Roavisha Maraquoi |
| The Ancestral Wellspring Overflows | feat | Roavisha Maraquoi |
| Vault Guard | feat | Vorlathi Worlanisi |

Kept on purpose: ancestry names (bantrid, copaxi, entu colony, izalguun, and so on), as
`sf2e-player-core` keeps its own; *infosphere*, used as a common noun; and *gap-touched*
as a trait of the versatile heritage whose feats carry it.

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for *Starfinder Galactic Ancestries* verbatim, and Grimoire shows it
wherever the content appears.

- <https://paizo.com/orclicense>

Starfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art, logos
or page images.