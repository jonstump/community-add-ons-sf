# Starfinder Alien Core

Content for the [`starfinder-2e`](../../character-sheets/starfinder-2e/) sheet, from
*Starfinder Alien Core* - the book of the system's strange biology and its bestiary.
It is meant to be installed with [`sf2e-player-core`](../sf2e-player-core/),
[`sf2e-tech-core`](../sf2e-tech-core/), [`sf2e-galactic-ancestries`](../sf2e-galactic-ancestries/)
and [`sf2e-gm-core`](../sf2e-gm-core/):

| File | Entries | What it holds |
| --- | --- | --- |
| `creature.json` | 194 | The book's creatures, with level, size, traits, AC, Hit Points, Hardness, speed, ability modifiers, Perception and senses, saves, skills, immunities, resistances and weaknesses, languages, and their Strikes, actions and spells |

The book's creatures are Foundry `npc` documents, so the pack holds one content
file. The same book's gear, feats and the system's hazards live in
[`sf2e-gm-core`](../sf2e-gm-core/), which the same run writes.

The `creature` type is this pack's own, declared in its `_meta.json` under
`content_types`. Grimoire shows it, read-only, in the Starfinder **Compendium** tab
on **1.12.0 or later**. Older Grimoire ignores the key and stores the entries as
written, so adding them to a published pack is safe.

## Where it comes from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
also carries Paizo's Starfinder Second Edition rules content as JSON, recording each
item's book and licence. The pack takes **Starfinder Alien Core only**, and only
items marked ORC. It was built at Foundry commit
`6b1bc5fd06080261a9ace4ab31307a9173a65f33`.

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

That one run writes **all five** Starfinder packs - [`sf2e-player-core`](../sf2e-player-core/),
[`sf2e-tech-core`](../sf2e-tech-core/), [`sf2e-galactic-ancestries`](../sf2e-galactic-ancestries/),
[`sf2e-gm-core`](../sf2e-gm-core/) and this one - from one shared id namespace, so they
never reuse each other's ids. Without `--system sf2e` the same converter rebuilds
[`pf2e-player-core`](../pf2e-player-core/).

The converter claims ids across the books in that run, the three player books first,
so their ids never move. Where a name is already taken, the later entry takes its
type as a suffix. *Starfinder Alien Core* feeds two packs from the one build: its
gear, feats and the system's hazards join [`sf2e-gm-core`](../sf2e-gm-core/) as they
always have, and its creatures form this pack, appended after it. The
[`sf2e-gm-core`](../sf2e-gm-core/) files are unchanged by this.

Foundry's descriptions are HTML with its own inline macros. The importer turns them
into plain paragraphs: `@Damage[6d6[fire]]` becomes "6d6 fire",
`@Check[reflex|dc:20|basic]` becomes "DC 20 basic Reflex", an action macro becomes the
action's name, a roll formula is said in words, a link reads as its own label or the
item or creature it names, a Foundry glossary reference reads as its words, and a
bare link to Foundry's own rules pages or effect items is dropped.

A creature's description is its public notes - the prose the book prints under its
entry - with the creature's own items folded in below, each under its name: its
Strikes, its actions, and the spells it knows.

The `attribution` in `_meta.json` is the book's own ORC notice, copied word for word
from the ORC notice printed on page 222 of the owner's copy of *Starfinder Alien
Core* on 2026-12-14, with its copyright line and authors list.

## Rules text only

Paizo licenses Starfinder's rules under ORC but keeps its world - planets, factions,
deities, the Drift - as Reserved Material. So the pack carries rules text only:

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
**Aballon**, the planet and its government **Jinsul**, the ooze-thing and its home
**Ukulam** and **Elindrae**, and the faction that sends the alloids, the **Dominion
of the Black**. Every one of them is absent from the four earlier packs, so all four
regenerate byte-identical.

Left out by name (a name matching a reserved term):

| Entry | Term |
| --- | --- |
| Driftdead Amalgam | Driftdead |
| Driftdead Crasher | Driftdead |
| Driftdead Returned | Driftdead |
| Jinsul Pontiff | Jinsul |
| Jinsul Trooper | Jinsul |
| Jinsul Warblooded | Jinsul |
| Ksarik | Ksarik |
| Pachinyam Swarm | Swarm |
| Proog Swarm | Swarm |
| Szynegator Swarm | Swarm |
| Tashtari | Tashtari |
| Tashtari Alpha | Tashtari |
| Terror of Ukulam | Ukulam |

Left out because a sentence that states its rule names the setting and the rule cannot be kept without it:

| Entry | Term in the rule |
| --- | --- |
| Athraxer | Swarm |
| Bastorox | Swarm |
| Corchaaz | Tabrid Minor |
| Corpse Fleet Recruiter | Pact Worlds |
| Corzad | Aucturn |
| Corzador | Aucturn |
| Deprimogon | Hell |
| Dreamer | Gap |
| Emganat | Swarm |
| Erabryth | Boneyard |
| Excuba | Drift |
| Ferrofluid Ooze | Pact Worlds |
| Free Captain | Pact Worlds |
| Free Captain Gunner | Pact Worlds |
| Gubbin | Gap |
| Hellknight Armiger | Hell |
| Hellknight Degradant | Hell |
| Hellknight Signifer | Golarion |
| Ichor Lord | Newborn |
| Illumantula | Stewards |
| Koruvi Endling | Veskarium |
| Liberoba Midwife | Newborn |
| Orocoran | Aucturn |
| Pachinyam | Daimalko |
| Plasma Ooze | Pact Worlds |
| Presulea Midwife | Newborn |
| Rendworm | Pact Worlds |
| Spined Renkroda | Castrovel |
| Thasteron Khefak | Drift |
| Thermatrod | Plane of Fire |
| Thresher Lord | Swarm |
| Veolisk | Golarion |
| Vracinea | Castrovel |
| Wahtunshna | Hell |
| Whiskered Renkroda | Castrovel |
| Yearling Arabuk | Akiton |

Kept on purpose: the species names the book's own creatures carry - *garaggakal*,
*haeshi-shaa*, *squox*, *jygyk*, *atlapak*, *surnoch*, *daipex*, *xenowarden* and
so on - as `sf2e-galactic-ancestries` keeps its own; *Akashic*, used both as the
dragons' species name and of the Akashic Record; *Eoxian* as a language; and
*infosphere*, used as a common noun.

## Licence

**ORC License.** The pack's `attribution` carries the ORC notice and Paizo's
attribution for *Starfinder Alien Core* verbatim, and Grimoire shows it wherever the
content appears.

- <https://paizo.com/orclicense>

Starfinder is a trademark of Paizo Inc., which is Reserved Material under the ORC
License; this pack is not published, endorsed, or specifically approved by Paizo.
Foundry's code is Apache-2.0; its artwork is not used. **Text only** - no art, logos
or page images.