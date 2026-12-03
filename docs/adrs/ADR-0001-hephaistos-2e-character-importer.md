---
status: accepted
date: 2026-12-03
decision-makers: [jonstump]
---

# ADR-0001: Import Hephaistos 2E characters with a YAML importer for the Pathbuilder export format

## Context and Problem Statement

[Hephaistos 2E](https://sf2e.hephaistos.online/) is a free Starfinder Second
Edition character builder. Players who build characters there have no way to
bring them into Grimoire: they would retype every score, skill, feat and item
by hand onto the `starfinder-2e` sheet (SPEC-0003). Grimoire reads characters
from other tools through **character importer** add-ons
(`importers/<id>/<id>.yml`, see [`docs/character-importers.md`](../character-importers.md)).
How should this repository import a Hephaistos 2E character?

Hephaistos 2E does not document its export. A real export, read while drafting
this ADR, shows that the character JSON from Hephaistos's menu is in
**Pathbuilder 2e's export format** (the format the Foundry module Pathmuncher
reads). It has a top-level `success` and a `build` object with `name`,
`class`, `level`, `ancestry`, `heritage`, `background`, `abilities`,
`proficiencies`, `feats`, `lores`, `equipment`, `weapons`, `armor`,
`spellCasters`, `money` and so on. It differs from a Pathfinder export only in
Starfinder data: the skills `computers` and `piloting` in `proficiencies`, and
a `grade` on each weapon. The upstream
[`pathbuilder-2e`](../../importers/pathbuilder-2e/pathbuilder-2e.yml)
importer already maps that format onto the `pathfinder-2e` sheet, and 37 of
the 41 sheet fields it fills have the same names on `starfinder-2e`.

## Decision Drivers

* **Any player can install it.** An importer that is YAML and reads only
  uploaded files can be installed by any user for their own account. A script
  needs an admin to allow and approve it.
* **No link import is possible.** Hephaistos needs sign-in, and no public share
  link or JSON endpoint per character could be found. Grimoire can only read
  a file the player downloads and uploads.
* **Recognise only Starfinder files.** The export is plain `.json` in a format
  another importer already claims, so `detect` must pick out Starfinder files
  specifically.
* **Leave derived values to the sheet.** The export carries worked-out totals
  (`acTotal`, attack bonuses, hit point parts). Importing them would freeze
  values the `starfinder-2e` sheet computes, as the importer guide warns.
* **Stay inside this fork's scope.** This fork adds Starfinder 2E. It should
  not change upstream add-ons it does not need to.

## Considered Options

* A YAML importer, `hephaistos-2e`, mapping the Pathbuilder format onto
  `starfinder-2e`, recognised by Starfinder's skills
* A script-backed importer (Python) that reads the export and returns the
  fields

## Decision Outcome

Chosen option: **a YAML importer, `hephaistos-2e`**, because every value the
sheet should take from the export is reachable with a path. The `pathbuilder-2e`
mapping proves the format needs no arithmetic, and a YAML importer reaches
every player instead of only servers whose admin approves a script.

Its shape:

- **Input:** uploaded file only, with no `url` block and no `extensions` (the
  export is plain `.json`).
- **Recognition:** `detect` holds `$.build.abilities` and
  `$.build[?(@.computers >= 0 && @.piloting >= 0)]`. The second path selects
  the `proficiencies` object only when it has both Starfinder skills, so an
  untrained character (both 0) is still recognised and a Pathfinder export is
  not. Both paths were checked against the sample with Grimoire's own JSONPath
  engine.
- **Mapping:** start from `pathbuilder-2e`'s mapping, with three changes:
  - Money goes to the sheet's `credits` field instead of the four coin fields.
  - `computers` and `piloting` are among the skills, which happens without
    extra work: the rank filters read every key in `proficiencies`, and only
    the sheet's skill names survive.
  - Weapon `grade` is left out: the sheet's strikes have no column for it.
    The strike columns Starfinder adds (range, ammo, capacity, expend,
    traits) have no source in the export and stay for the player to fill.
- **Left to the sheet:** hit points, AC, speed, attack and damage totals and
  armour proficiencies. As in `pathbuilder-2e`, the saves, skills and lore
  ranks are imported, because training picked at later levels cannot be
  derived.
- **`pathbuilder-2e` stays unchanged.** Its `detect` (`$.build.abilities`,
  `$.build.proficiencies`) also matches a Hephaistos file, so Grimoire asks
  the player to choose between the two importers. Picking "Pathbuilder 2e"
  would build the character on the Pathfinder sheet. The importer's
  description and the importers README say which one to pick.

### Consequences

* Good, because players import a Hephaistos character by uploading the file
  they already download for Foundry, with no admin involvement.
* Good, because the importer is a page of YAML closely following an existing,
  tested importer, so it is cheap to review and maintain.
* Good, because the stricter `detect` means the new importer never claims a
  Pathfinder file.
* Bad, because every Hephaistos upload shows a choice between two importers,
  and the wrong pick builds the character on the wrong sheet. Narrowing
  `pathbuilder-2e`'s `detect` would remove the prompt, but it changes an
  upstream add-on. That is left for upstream to decide.
* Bad, because the format is undocumented. A Hephaistos update could rename
  keys without notice, and the importer would quietly import less. The test
  fixture pins the shape the importer expects.
* Neutral, because any other tool that writes Starfinder data in the Pathbuilder
  format (for example a Pathbuilder "Starbuilder", if it ships) would also be
  recognised. The importer name and description say Hephaistos, the only
  source checked.

### Confirmation

* `scripts/build_index.py` validates the manifest and lists it in
  the repository's root `index.json` with the other add-ons.
* Grimoire's `test_bundled_importers.py` loads the importer through
  Grimoire's validator, which compiles every path and fails on a field the
  `starfinder-2e` sheet lacks. It runs in this repo's `grimoire-contract` CI
  job.
* A hand-built fixture with the shape of a Hephaistos export (never a real
  player's file) checks:
  - `detect` accepts it, and accepts the untrained variant;
  - `detect` rejects the same file with `computers` and `piloting` removed;
  - the mapped fields land on the sheet.
* Importing a real export in a Grimoire instance and reading the result on the
  sheet, including **All values**, before the PR.

## Pros and Cons of the Options

### A YAML importer, `hephaistos-2e`

A manifest in `importers/hephaistos-2e/hephaistos-2e.yml` targeting
`starfinder-2e`, modelled on `pathbuilder-2e`.

* Good, because any user can install it for their own account.
* Good, because Grimoire's validator checks every path and field at load time,
  so a mapping mistake fails CI rather than a player's import.
* Good, because there is no code to trust, run or sandbox.
* Neutral, because YAML has no arithmetic. That suits the importer guide's rule
  to import choices and leave totals to the sheet.
* Bad, because a value that needs reshaping (for example joining Hephaistos's
  coin denominations into one credits figure) cannot be computed. It can only
  be read from one place or left out.

### A script-backed importer (Python)

A manifest with `script.entry` and a Python module that receives the parsed
export and returns `fields`, as `dndbeyond` and `dicecloud-v1` do.

* Good, because it can reshape anything: combine money denominations, handle a
  future format change in code, or read several export variants.
* Good, because it could choose which values to trust when the export disagrees
  with itself.
* Bad, because an admin has to allow add-on scripts and approve this one, so
  most players could not install it themselves.
* Bad, because it is code to review, test and maintain (the two existing
  script importers are 600-750 lines each), for a format the YAML engine
  already reads.
* Bad, because it brings no benefit until the format needs something YAML
  cannot express, and the sample shows it does not.

## Architecture Diagram

```mermaid
flowchart LR
    H["Hephaistos 2E<br/>menu → download JSON"] --> F["export.json<br/>Pathbuilder format<br/>+ computers, piloting"]
    F -->|player uploads| G["Grimoire<br/>Characters → Import"]
    G --> D{"which importers'<br/>detect match?"}
    D -->|"$.build.abilities +<br/>computers & piloting"| N["hephaistos-2e<br/>(new, YAML)"]
    D -->|"$.build.abilities +<br/>$.build.proficiencies"| P["pathbuilder-2e<br/>(upstream, unchanged)"]
    N --> C["player picks<br/>Hephaistos 2E"]
    P --> C
    C --> S["starfinder-2e sheet<br/>scores, ranks, feats, spells,<br/>strikes, gear, credits"]
    S --> X["sheet computes HP, AC,<br/>speed, totals"]
```

## More Information

* **Format evidence:** one real Hephaistos 2E export, kept out of the
  repository in the gitignored `.sdd/hephaistos/`. Only third-party pages
  describe the export: the Foundry module
  [SF2e Character Forge](https://foundryvtt.com/packages/sf2e-character-forge)
  calls it Hephaistos 2E's "Pathmuncher JSON export", and the
  [Hephaistos Foundry guide](https://hephaistos.azurewebsites.net/docs/guides/vtt-support/foundry-vtt)
  describes downloading the JSON from the top-left menu.
* **Link import ruled out:** Hephaistos 2E signs in through WorkOS and
  documents no share link or API, so an importer `url` block has nothing to
  fetch.
* **Open for the spec:**
  - Where Hephaistos records Starfinder credits. The sample has every coin
    field at 0, so an export with credits is needed to map `credits`.
  - Whether `breakdown` (the ability boosts by source) holds anything the
    sheet should keep, and whether a weapon's `grade` belongs in the strike's
    name.
* **Governs:** the importer spec to come, which will `requires: [SPEC-0003]`
  for the `starfinder-2e` sheet's fields.
* **Licence:** the importer copies no rules text. It moves the player's own
  choices between two tools. Hephaistos uses Paizo's Community Use Policy.
  `attribution` credits Hephaistos as the tool, as `pathbuilder-2e` credits
  Pathbuilder.

### Clarification Log

1. **Sample file**: read the shape from a real export? → *Yes*, saved to
   `.sdd/hephaistos/` (gitignored). It showed the Pathbuilder format.
2. **Importer kind**: YAML or script? → *YAML only.*
3. **Input**: file or also link? → *Uploaded file only.*
4. **Overlap with `pathbuilder-2e`**: narrow its `detect`, or leave it? →
   *Leave it unchanged*, and document which importer to pick.
