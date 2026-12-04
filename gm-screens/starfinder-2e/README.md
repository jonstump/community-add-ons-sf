# Starfinder 2e

A GM screen board for Starfinder Second Edition: the party's hit points,
temporary hit points, AC, Perception, saving throws, class DC, hero points,
dying and wounded, read from the
[`starfinder-2e`](../../character-sheets/starfinder-2e/) sheet; an initiative
tracker; every condition from *Starfinder Player Core* and the shared ones from
*Pathfinder Player Core*, in two alphabetical panels; and a scratch note.

A GM applies it from **GM screen → Board → Community presets** in a campaign
they run. It changes that campaign's board and nothing else.

## Where the conditions come from

The [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
carries Paizo's condition items as JSON, recording each item's book and licence.
The panels take **both Player Cores** - *Starfinder Player Core*
(`packs/sf2e/conditions/`) and *Pathfinder Player Core* (`packs/pf2e/conditions/`) -
and only items marked ORC; where the two hold the same name, the Starfinder item
wins. It was generated at Foundry commit
`6b1bc5fd06080261a9ace4ab31307a9173a65f33`.

```bash
git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
cd pf2e && git checkout 6b1bc5fd06080261a9ace4ab31307a9173a65f33
git sparse-checkout set packs/pf2e/conditions packs/sf2e/conditions static/lang
# then, from this repository
python3 scripts/foundry-pf2e/gm_screen.py /path/to/pf2e
python3 scripts/build_index.py
```

**The two `Conditions…` panels are generated - do not hand-edit them.** The
generator rewrites only their `title` and `config.sections`, so layout changes
made by hand - moving a panel, resizing it, editing the party stats or the
initiative tracker - survive a regeneration; a rerun with nothing changed in
Foundry leaves the file byte-for-byte identical.

## Left out

| Condition | Reason |
| --- | --- |
| Cursebound | From *Pathfinder Player Core 2*, and only the Pathfinder oracle gains it - no Starfinder character can have it. |

## Licence

**ORC License.** The preset's `attribution` carries the ORC notice and names
both Player Cores; the full attribution, with each book's designers and
authors, follows.

- <https://paizo.com/orclicense>

This product is based on the following Licensed Material: Pathfinder Player
Core © 2023, Paizo Inc.; Designers: Logan Bonner, Jason Bulmahn, Stephen
Radney-MacFarland, and Mark Seifter. Authors: Alexander Augunas, Kate Baker,
Logan Bonner, Jason Bulmahn, Carlos Cabrera, Calder CaDavid, James Case,
Eleanor Ferron, Steven Hammond, Joan Hong, Vanessa Hoskins, James Jacobs,
Jenny Jarzabski, Erik Keith, Dustin Knight, Lyz Liddell, Luis Loza, Patchen
Mortimer, Dennis Muldoon, Stephen Radney-MacFarland, Mikhail Rekun, David N.
Ross, Michael Sayre, Mark Seifter, Kendra Leigh Speedling, Mark Thompson,
Clark Valentine, Andrew White, Landon Winkler, and Linda Zayas-Palmer.

This product is based on the following Licensed Material: Starfinder Player
Core © 2025 Paizo Inc., Authors: Jessica Catalan, Thurston Hillman, Jenny
Jarzabski, Mike Kimmel, and Dustin Knight.

Pathfinder, Starfinder and their trademarks are Paizo Inc.'s Reserved Material
under the ORC License; this preset is not published, endorsed, or specifically
approved by Paizo. The conditions text is converted from the Pathfinder Second
Edition system for Foundry Virtual Tabletop, whose code is Apache-2.0; its
artwork is not used. **Text only** - no art, logos or page images.
