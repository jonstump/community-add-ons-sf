# Starfinder 2e

A GM screen board for Starfinder Second Edition:

- the party's hit points, temporary hit points, AC, Perception, saving throws,
  class DC, hero points, dying and wounded, read from the
  [`starfinder-2e`](../../character-sheets/starfinder-2e/) sheet;
- an initiative tracker;
- every condition, in a two-panel summary table with nothing to click;
- checks and DCs, dying and recovery, and building encounters, in panels with
  no tabs;
- combat, senses and exploration, skills and downtime, Starfinder's own rules
  (hacking and cinematic starship scenes) and the subsystems, in tabbed panels;
- a scratch note.

A GM applies it from **GM screen → Board → Community presets** in a campaign
they run. It changes that campaign's board and nothing else.

## Where the reference text comes from

The eleven reference panels are generated from the Starfinder **GM Screen
journal** of the [Pathfinder Second Edition system for Foundry VTT](https://github.com/foundryvtt/pf2e)
(`packs/sf2e/journals/gm-screen.json`), at Foundry commit
`6b1bc5fd06080261a9ace4ab31307a9173a65f33`. The journal records no licence for
its pages, so the generator takes only the 45 pages in its page list, each
checked against the book it comes from. Each section ends with the journal's own
source line, such as *Source: Starfinder GM Core pg. 53*, to say where to read
further.

```bash
git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
cd pf2e && git checkout 6b1bc5fd06080261a9ace4ab31307a9173a65f33
git sparse-checkout set packs/sf2e/journals static/lang
# then, from this repository
python3 scripts/foundry-pf2e/gm_screen.py /path/to/pf2e
python3 scripts/build_index.py
```

**The eleven reference panels are generated: do not hand-edit them.** The
generator rewrites only their sections (and the two conditions panels' titles),
so layout changes made by hand - moving or resizing a panel, editing the party
stats or the initiative tracker - survive a regeneration. A rerun with nothing
changed in Foundry leaves the file byte-for-byte identical.

Two things in the journal are handled on purpose:

- **Dazzled.** The journal's conditions table gives Dazzled the rules of
  concealed. The generator uses Dazzled's own rules and says so when it runs.
- **Embedded actions.** Influence and Infiltration embed action entries that
  are not in Foundry's Starfinder packs, so their books can't be checked. They
  are left out, and their headings remain. Read those actions in *Starfinder GM
  Core*.

Reserved Material (setting names) is removed with this repository's `sf2e` and
`pf2e` denylists, as in the content packs.

## Pages

| Panel | Pages, in section order |
| --- | --- |
| Conditions (both halves) | Conditions |
| Checks and DCs | Simple DCs, DCs by Level, DC Adjustments, Creature Identification |
| Dying and Recovery | Death, Dying and Unconscious; Hero Points; Treat Wounds |
| Building Encounters | XP Awards, Encounter Budget, Monster Adjustments |
| Combat | Basic Actions, Bonuses and Penalties, Terrain and Cover, Size and Reach, Falling, Counteracting, Special Battles, Summon Trait, Traits |
| Senses and Exploration | Light, Senses, Detecting Creatures, Detecting and Stealth with Other Senses, Exploration Activities, Travel Speed, Resting, Weather Effects, Environmental Damage, Structures and Force Open DCs |
| Skills and Downtime | Skill Actions, Bulk and Encumbered, Earn Income Tasks, Downtime Events, Cost of Living, Treasure, Improving Equipment |
| Starfinder | Hacking, Cinematic Starship Scenes |
| Subsystems | Victory Points, Influence, Attitudes, Research, Chases, Infiltration |

| Page | Book | Pages |
| --- | --- | --- |
| Conditions | *Starfinder Player Core* | 435–441 |
| Simple DCs | *Starfinder GM Core* | 52–53 (also *Player Core* 184) |
| DCs by Level | *Starfinder GM Core* | 52–53 |
| DC Adjustments | *Starfinder GM Core* | 52–53 |
| Creature Identification | *Starfinder GM Core* | 53–54 (also *Player Core* 189–190) |
| Death, Dying and Unconscious | *Starfinder Player Core* | 402–404, 436–437 |
| Hero Points | *Starfinder Player Core* | 404–405 (also *GM Core* 57) |
| Treat Wounds | *Starfinder Player Core* | 201–203 |
| XP Awards | *Starfinder GM Core* | 56–57 |
| Encounter Budget | *Starfinder GM Core* | 74–75 |
| Monster Adjustments | *Starfinder Alien Core* | 7–8, 204–206 |
| Basic Actions | *Starfinder Player Core* | 408–410 |
| Bonuses and Penalties | *Starfinder Player Core* | 391–392 |
| Terrain and Cover | *Starfinder Player Core* | 415–417 |
| Size and Reach | *Starfinder Player Core* | 413 |
| Falling | *Starfinder Player Core* | 410, 413 |
| Counteracting | *Starfinder Player Core* | 421–423 |
| Special Battles | *Starfinder Player Core* | 428 (also *GM Core* 30–32) |
| Summon Trait | *Starfinder Player Core* | 299, 369 |
| Traits | *Starfinder Player Core* | 298–300 |
| Light | *Starfinder Player Core* | 424 |
| Senses | *Starfinder Player Core* | 424–425 |
| Detecting Creatures | *Starfinder Player Core* | 424–426 |
| Detecting and Stealth with Other Senses | *Starfinder Player Core* | 424–425 |
| Exploration Activities | *Starfinder Player Core* | 429–431 |
| Travel Speed | *Starfinder Player Core* | 430 (also *GM Core* 36) |
| Resting | *Starfinder Player Core* | 431 (also *GM Core* 43–44) |
| Weather Effects | *Starfinder GM Core* | 97–99 |
| Environmental Damage | *Starfinder GM Core* | 92, 98–100 |
| Structures and Force Open DCs | *Starfinder GM Core* | 95, 98 |
| Skill Actions | *Starfinder Player Core* | 184–186 |
| Bulk and Encumbered | *Starfinder Player Core* | 234–235, 436 |
| Earn Income Tasks | *Starfinder Player Core* | 185–187 |
| Downtime Events | *Starfinder GM Core* | 46–47 |
| Cost of Living | *Starfinder GM Core* | 49–50 (also *Player Core* 243) |
| Treasure | *Starfinder GM Core* | 58–59 |
| Improving Equipment | *Starfinder Player Core* | 236–237, 268–269 |
| Hacking | *Starfinder GM Core* | 221–224 (also *Player Core* 194–195) |
| Cinematic Starship Scenes | *Starfinder GM Core* | 225–231 |
| Victory Points | *Starfinder GM Core* | 205–207 |
| Influence | *Starfinder GM Core* | 208–211 |
| Attitudes | *Starfinder Player Core* | 199, 435–441 (also *GM Core* 31) |
| Research | *Starfinder GM Core* | 211–213 |
| Chases | *Starfinder GM Core* | 213–216 |
| Infiltration | *Starfinder GM Core* | 217–220 |

### Left out

| Pages | Why |
| --- | --- |
| GM Screen, Playing the Game, Running the Game, Subsystems and Variant Rules, Player Screen | The journal's index pages: links to other pages, no rules of their own. |
| Automatic Bonus Progression, Free Archetype, Gradual Attribute Boosts, Proficiency without Level, Ancestry Paragon, Skill Paragon, Level 0 Characters, Galactic Hero Points | Variant rules, which a table opts into; left out of a general screen. Gradual Attribute Boosts also comes from a Pathfinder book. |

## Licence

**ORC License.** The preset's `attribution` carries the ORC notice and names
the three books; the full attribution, with each book's authors, follows.

- <https://paizo.com/orclicense>

This product is based on the following Licensed Material: Starfinder Player Core © 2025 Paizo Inc., Authors: Jessica Catalan, Thurston Hillman, Jenny Jarzabski, Mike Kimmel, and Dustin Knight.

This product is based on the following Licensed Material: Starfinder GM Core © 2025 Paizo Inc., Authors: Jessica Catalan, Thurston Hillman, Jenny Jarzabski, Mike Kimmel, and Dustin Knight.

This product is based on the following Licensed Material: Starfinder Alien Core © 2025 Paizo Inc. Authors: Kate Baker, Lau Bannenberg, Rigby Bendele, Vishesh Bhartiya, Joseph Blomquist, Jeremy Blum, Tineke Bolleman, Brent Bowser, Michael Bramnik, Patrick Brennan, Charlie Brooks, Jessica Catalan, Brite Cheney, Jeremy Corff, Caryn DiMarco, Anthony Dollinger, Steve Fidler, Kim Frandsen, Andrew D. Geels, Basheer Ghouse, Sen H.H.S., Katrina Hennessy, Thurston Hillman, Joan Hong, Jenny Jarzabski, Sara Jeffers, Mikko Kallio, Lysle Kapp, Mike Kimmel, Dustin Knight, Cole Kronewitter, Mahpiya, Letterio Mammoliti, Randal Meyer, Jacob W. Michaels, Matt Morris, Dennis Muldoon, Quinn Murphy, Elizabeth V Nold, Chesley Oxendine, Emily Parks, Glen Parnell, Randy Price, Kyle T. Raes, Jessica Redekop, Erin Roberts, James Rodehaver, David N. Ross, Pidj Sorensen, Joel Southall, Kendra Leigh Speedling, Drew Taylor, Sam W Tennyson, Jalen Todd, Ruvaid Virk, Viditya Voleti, Christopher Wasko, Nicholas Wasko, Jackson Wery, Shan Wolf, and Basil Wright.

Pathfinder, Starfinder and their trademarks are Paizo Inc.'s Reserved Material
under the ORC License; this preset is not published, endorsed, or specifically
approved by Paizo. The reference text is converted from the Pathfinder Second
Edition system for Foundry Virtual Tabletop, whose code is Apache-2.0; its
artwork is not used. **Text only** - no art, logos or page images.
