# Design: Starfinder 2E Starship Sheet

## Context

[SPEC-0004](spec.md) adds a starship sheet for *Starfinder Tech Core*'s
tactical starship combat. It is a sheet in the
[SPEC-0001](../character-sheet-format/spec.md) format, and a sibling of the
`starfinder-2e` character sheet from [SPEC-0003](../starfinder-2e/spec.md),
which left starships out.

Sources, and what each was used for:

- **Paizo's printed starship sheet** (the owner's PDF, shared only as a
  screenshot in conversation and never committed). It was used for the set of
  values a ship records, not for its look. It records:
  - the name, class line, player and level;
  - AC with a Pilot box, Circumstance Evade +1/+2, and cover;
  - Fortitude, Reflex and Will, each with a Helmed value;
  - sensor range and speed in zones, and expansion bays;
  - Hit Points and Shield Points (maximum and current), ten Compromised boxes
    and a Wrecked box;
  - resistances and immunities, and traits;
  - two default battle stations and up to seven customizable ones, each with P,
    Grade, Station Name, Upgrades and a default upgrade.
- **The book's filled-in example** of that sheet (also from the owner's PDF,
  shared as a screenshot, never committed): a level-1 Explorer. It shows:
  - Evade's +1 and +2 and cover's +4 printed on the sheet, not written in, with
    "or" between Evade and cover;
  - frame AC 15 and the pilot's 17 in separate boxes;
  - 24 HP, 11 SP, Fortitude +8, Reflex +6, Will +9, Speed 3 and sensor range 7;
  - stations numbered 1 to 6 in the P column: Pilot's Console and Generator as
    defaults, the Generator alone with a default upgrade, then four
    customizable ones, all Commercial;
  - four expansion bays holding five entries, because crew quarters is marked
    "free slot".
- **Tech Core rules on Archives of Nethys**, from `rules/1329` and its children
  (frames, battle stations, grades, helming, saving throws, shields, taking
  damage, becoming compromised, equipment). Facts taken from them:
  - Three frames, each with a 20-level table of HP, SP, AC, saves and Speed,
    and a level-1 sensor range. All are Medium with the tech trait, and each
    has four expansion bays.
  - Each frame has two default stations, which can't be changed, and four
    customizable slots.
  - Station grades advance with ship level, on two tracks.
  - The pilot's console, quoted from the book by the owner: "The starship's AC
    is equal to your Piloting DC if it's higher. It gains an item bonus to its
    AC equal to its Helmed AC Bonus and an item bonus to its Reflex saves equal
    to its Helmed Reflex Bonus value."
  - Evade gives +1 or +2 circumstance to AC.
  - Stick To Cover gives +2 circumstance to AC and Reflex. The printed sheet
    gives cover +4, so the two disagree (see "Cover as a toggle with an
    editable bonus").
  - At 0 HP the ship becomes compromised, from 1 to 10. Each round it makes a
    flat check against DC 10 + the value, and it is destroyed at 10. Once it
    recovers, it becomes wrecked.
  - Archives of Nethys lists Tech Core under its ORC notice, consistent with
    Foundry recording Tech Core items as ORC.
- **Foundry VTT** has no starship pack at commit `6b1bc5fd`, so nothing is
  generated from it.

Grimoire limits that shape the design:

- Expressions may be at most 64 levels deep and 20,000 characters long.
- A list may have 20 columns and 500 rows.
- `list` columns may be `select` and may carry a per-row `default_from`, so a
  station's grade can follow ship level.

## Goals / Non-Goals

### Goals

- A sheet a Starfinder table can use for its ship at once, with every frame
  value filled from frame and level and still editable.
- Defense arithmetic that follows the rules text exactly: the pilot's DC as AC,
  item bonuses from the helmed console, and circumstance bonuses that don't
  stack.
- Combat state the table updates live: HP, SP, compromised with its DC, and
  wrecked.

### Non-Goals

- A content pack of frames, stations, upgrades, weapons or expansion bays. In
  v1 they are player-filled. A later spec can add a catalog from Tech Core,
  with ORC attribution and Reserved Material checks.
- Turn-by-turn automation: station actions, initiative, damage applied
  automatically to shields then hull, compromised checks rolled for you.
- Ground vehicles. Starships from books other than Tech Core can still be
  entered with frame Other.
- Linking crew character sheets to stations. Grimoire sheets don't reference
  other characters, so the pilot's Piloting DC is typed in.

## Decisions

### A separate sheet, not part of `starfinder-2e`

**Choice**: A new sheet id, `starfinder-2e-starship`.
**Rationale**: A ship is its own record, with no ancestry, skills or spells.
Grimoire stores each sheet's records separately, so a table keeps one ship
alongside its characters.
**Alternatives considered**:
- Fields on the character sheet: every character would carry ship data, and
  several characters would duplicate one ship.

### Frame statistics as generated formulas

**Choice**: A `frame` select plus `level`. Each frame statistic is a
`default_from` formula generated from the frame tables, with Other yielding
`''`.
**Rationale**: This works with nothing installed, which SPEC-0001 requires.
Levelling up refreshes every untouched value, and overrides still win.
Generating the formulas from data in a committed script keeps 420 numbers
reviewable in one place, the way the SF2E skill formulas were generated from
one template.
**Alternatives considered**:
- Player-typed values, like the printed sheet: every value is looked up and
  re-entered at each level.
- A content pack of frame-and-level entries: needs a pack installed, the player
  re-picks an entry at each level, and it adds a pack for 60 rows of numbers.

### Balanced lookups to fit the expression limits

**Choice**: Each per-level lookup is a binary split on level (`level <= 10 ?
(level <= 5 ? … : …) : …`), nested under one frame ternary.
**Rationale**: A 20-deep chain per frame comes close to Grimoire's 64-deep
limit. A balanced tree is about 6 deep, and each formula stays well under 2,000
characters.

### AC exactly as the pilot's console text reads

**Choice**: `max(frame_ac, piloting_dc) + helmed_ac_bonus + max(evade,
cover ? cover_bonus : 0)`.
**Rationale**: The book sets AC to the Piloting DC if that's higher, then grants
an item bonus. In PF2E's bonus rules, an item bonus applies to the resulting
AC, and circumstance bonuses don't stack, so only the larger of Evade and
cover counts.

### Helmed bonuses as defaults that can be overridden

**Choice**: The Helmed AC and Reflex bonuses default from the pilot's console
grade at ship level. The Fortitude and Will bonuses default to 0. All four are
fields.
**Rationale**: Only the pilot's console's bonus table was confirmed. Other
stations, or a console below its default grade, can be entered by hand.

### Cover as a toggle with an editable bonus

**Choice**: A cover checkbox plus a `cover_bonus` that defaults to 4. It
applies to AC through the circumstance maximum, and to Reflex.
**Rationale**: Paizo's sheet prints "+4 Cover" as part of the form, in the
blank and in the book's example, next to Evade's printed +1 and +2. The sheet
follows it. The rules text read earlier gives Stick To Cover +2. That may be a
different case, such as an action rather than standing cover. The editable
bonus covers both until the book settles it.
**Alternatives considered**:
- Default 2, from Stick To Cover: contradicts the book's own sheet.

### Station number and default upgrade

**Choice**: P is short text holding the station's number. The layouts show the
default-upgrade cell only on rows whose default checkbox is set, with a
`<g-if>` on the row inside the stations' `<g-repeat>`.
**Rationale**: The book's example fills P with 1 to 6 down the stations, so P
numbers them. Only its Generator, a default station, has a default upgrade, and
the customizable stations have no box for one. Grimoire's per-row `visible_if`
exists only for a `content_list`'s per-entry fields, not for the columns of a
plain `list`, so hiding the cell is the layout's job (#12).

### Expansion bay slots and free bays

**Choice**: An overridable `default_from` slot count (4 for each frame), a
**free** checkbox per bay, and slots used counted from bays not marked free,
with a validator warning when over.
**Rationale**: The example records five bays in four slots, because comfortable
crew quarters take a free slot. A plain row count would read 5 of 4.

### Battle stations as one list with per-row grade

**Choice**: One `list`, with a station-type select and a `default` checkbox. The
grade is a per-row `default_from` keyed on the station type's track and on ship
level.
**Rationale**: Frames differ in which stations are default, and later books may
add slots. A list handles any number of stations, and one grade formula serves
every row.
**Alternatives considered**:
- Nine fixed station groups, as on the printed sheet: 50-plus fields, and a
  fixed slot count.

## Architecture

```mermaid
flowchart LR
    subgraph gen["scripts/starfinder-2e-starship/"]
        T["frame tables (data)<br/>Tech Core, cited"] --> G["generator<br/>balanced level lookups"]
    end
    G -->|writes default_from formulas| J
    subgraph sheet["character-sheets/starfinder-2e-starship/"]
        J["starfinder-2e-starship.json"]
        L[".html .css .mobile.*"]
        R["README.md"]
    end
    J --> B["build_index.py"] --> I["character-sheets/index.json"]
    J --> K["grimoire-contract tests"]
```

How the defenses are worked out:

```mermaid
flowchart TB
    F["frame + level"] --> FAC["frame AC"]
    F --> SV["base Fort / Ref / Will"]
    LV["level"] --> HAC["Helmed AC bonus<br/>(pilot's console grade)"]
    LV --> HRF["Helmed Reflex bonus"]
    PD["Piloting DC (typed)"] --> MX["max(frame AC, Piloting DC)"]
    FAC --> MX
    EV["Evade 0/+1/+2"] --> CI["max(Evade, cover bonus)"]
    CV["cover toggle + bonus (2)"] --> CI
    MX --> AC["AC"]
    HAC --> AC
    CI --> AC
    SV --> RF["Reflex"]
    HRF --> RF
    CV --> RF
```

## Risks / Trade-offs

- **Numbers typed from the frame tables may be wrong** → the generator holds
  them as one cited table. The README says which book and section each comes
  from. A test re-checks a few rows (Bulwark 5, Explorer 8, Skirmisher 20)
  against the spec's scenarios, and the book's level-1 Explorer is a fourth.
  A disagreement between the typed table and the book's example stops the
  work for the owner to check.
- **Sensor range may change with level** → it defaults to the level-1 value
  and stays editable, until a per-level rule is found.
- **Unknown printed-sheet marks** (P, the circles beside the saves and sensor
  range) → P is free text, and the circles are left out. See Open Questions.
- **Trade dress** → the layouts are designed from scratch. The README states
  that only the printed sheet's values informed the fields.
- **Licence certainty** → ORC is recorded from two independent sources
  (Archives of Nethys's notice, and Foundry's records). Confirm against the
  book's own ORC notice before publishing.

## Migration Plan

Greenfield:

1. Write the generator and its tables.
2. Generate the sheet JSON.
3. Build the layouts and README.
4. Rebuild the index.

Rollback: remove the sheet directory and rebuild the index.

## Open Questions

- ~~What is the printed sheet's "P" column?~~ The book's example numbers the
  stations 1 to 6 in it. It stays short text.
- What do the circles beside Fortitude, Reflex, Will and sensor range mark?
  The Bulwark frame mentions "extended sensor range", so one may be that.
- Sensor range: the book's level-1 Explorer shows 7 zones, where the frame
  table read earlier gives 6. The sheet keeps 6 until the book's table is
  checked. One possibility is 6 plus an extended-sensors mark.
- Does sensor range change with level?
- Cover: the printed sheet gives +4, and Stick To Cover was read as +2. The
  default follows the sheet (+4) until the book's cover rule is checked.
- The level-8 Explorer's Reflex of +16 is a steep climb from +6 at level 1.
  Check it against the book's table when the generator's data is typed.
- What Helmed save bonuses do stations other than the pilot's console grant?
- Should a later spec add catalogs of stations, upgrades, weapons and
  expansion bays from Tech Core?

## Clarification Log

Grilling per `shared-patterns.md § "Grill-First Interrogation Pattern"`, two
rounds.

Round 1 (asked first; the owner answered with the printed sheet instead):

1. **Source** → The owner's purchased PDF, used for reference only and never
   committed. The printed sheet was shared as a screenshot. Trade dress must
   not be copied.
2. **Scope, parts and vehicles** → Settled from the printed sheet: a ship
   record plus combat state, player-filled stations and bays, starships only.

Round 2 (the owner answered with the rules link and book text):

3. **Rules source** → Archives of Nethys, `rules/1329` and children.
4. **Pilot's console AC** → From the book: AC is the Piloting DC if higher,
   plus the Helmed AC item bonus.
5. **Station P, frame statistics, cover value** → Unanswered. Recorded with the
   recommended defaults:
   - P as free text;
   - statistics computed from frame and level;
   - cover as an editable bonus defaulting to +2.

   The owner may revise any of them before planning.

Round 3 (the owner shared the book's filled-in example sheet, 2026-12-02):

6. **Evade and cover** → +1, +2 and +4 are printed on the form. Cover's default
   becomes +4.
7. **P** → station numbers.
8. **Default upgrade** → default stations only.
9. **Expansion bays** → a free bay takes no slot. Slots are counted against the
   frame's four.
10. **Explorer level 1** → added as a scenario. Sensor range 7 against the
    table's 6 is left open.

Call graphs were not generated: the work is a sheet document and one small
generator.
