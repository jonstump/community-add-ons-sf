---
status: accepted
date: 2026-12-19
decision-makers: [jonstump]
related: [ADR-0001, ADR-0005, ADR-0006]
---

# ADR-0008: Import Grimoire characters into Foundry as actors, with a converter for each game system

## Context and Problem Statement

The `grimoire-foundry` module (`integrations/grimoire-foundry/`) lets a GM
browse their Grimoire library from Foundry VTT and import maps, tokens and
audio. For a campaign's characters it imports only the token image: the Campaign
tab (`scripts/browser-app.js`, `loadCampaign`) lists members with a token, and
`applyToken` in `scripts/importers.js` puts that image on a new actor of the
system's default type. Nothing from the character sheet reaches Foundry.

Grimoire already serves the sheet. `GET /api/characters?campaign_id=` lists a
party, and `GET /api/characters/:id` returns the character's stored `data` and
freshly evaluated `computed` values. `GET /api/characters/:id/portrait` returns
the portrait, and `GET /api/characters/schemas/:schema_id` returns the sheet's
field definitions. An API key reaches all of these with **Read** on the
`characters` permission (Grimoire `docs/api.md`, "API keys"). Grimoire's
changes after 1.12.0 also let AI assistants connected over MCP read the same
sheets.

How should the module turn a Grimoire character into a Foundry actor, when every
Foundry game system stores its actors differently, and every Grimoire sheet
stores its fields differently?

## Decision Drivers

* **Useful for every sheet on day one.** Grimoire has more than fifteen sheets
  in this repository alone. An import that only works for one of them leaves
  most tables with nothing.
* **Real actors for the systems this fork maintains.** A PF2E or SF2E character
  should arrive with its ancestry, class, feats, spells and equipment as working
  Foundry items, not as text to retype.
* **Reuse Foundry's own content.** Our PF2E and SF2E packs (ADR-0005, ADR-0006)
  are converted from the Foundry pf2e data, and their entry ids are slugs of the
  Foundry item names (`scripts/foundry-pf2e/import_pf2e.py`). A sheet's
  `{_ref, _source}` picks can therefore be matched to items in Foundry's own
  compendiums instead of being rebuilt.
* **Re-importing must not duplicate or wipe play.** A GM re-imports after a
  level-up. That must update the existing actor and keep the HP and conditions
  the table has been tracking.
* **No build step, no new dependency.** The module is plain JavaScript loaded by
  Foundry, and stays that way.
* **The key stays read-only.** The key lives in the GM's browser where other
  modules can read it (module README, "Connect"), so the import adds only
  `characters: read`.

## Considered Options

* **Converters in the module, one per Grimoire sheet and Foundry system, with a
  generic fallback**
* **Generic actors only**: portrait, token and the sheet copied into the
  biography, for every sheet
* **Convert to Pathbuilder JSON** and hand it to an existing Pathbuilder importer
  in Foundry

## Decision Outcome

Chosen option: "**Converters in the module, one per Grimoire sheet and Foundry
system, with a generic fallback**", because it is the only option that gives
both every sheet an import and the sheets this fork maintains a real actor. The
generic fallback *is* the second option, kept as the path for any pair without
a converter, so nothing it offers is lost.

What the import does:

1. **Listing.** The Campaign tab lists the campaign's characters from
   `/api/characters?campaign_id=`, not only the members with a token. Each
   shows its portrait and its sheet's name.
2. **Choosing a converter.** Converters are registered by the pair of Grimoire
   `schema_ref` and Foundry `game.system.id`. The first converters are
   `pathfinder-2e` → `pf2e`, then `starfinder-2e` → `sf2e`, which shares most of
   the PF2E converter. Every other pair, including the SF2E starship sheet,
   Wicked Ones and the other Forged in the Dark sheets, uses the generic
   converter until someone asks for a dedicated one.
3. **The generic converter** creates an actor of the system's default type
   (as `applyToken` does today) with the portrait and token, and writes the
   sheet's filled-in fields and calculated values into the actor's biography,
   labelled with the sheet's field labels.
4. **The PF2E and SF2E converters** build the actor from the Foundry system's
   own compendium items: ancestry, heritage, background and class first, then
   feats, spells and equipment. A sheet pick is matched by its `_ref` slug
   against the Foundry item's slug, and by name when the slug misses. Ability
   values, HP and proficiencies are set from the sheet's values.
5. **Unmatched picks** (a custom entry, or one with no Foundry item) become a
   plain item with the entry's name and description, and are listed in the
   import report. Nothing is dropped silently.
6. **Re-import.** The Grimoire character id is stored in the actor's
   `flags.grimoire-foundry.characterId`. Importing a character that already has
   an actor updates that actor. The build is replaced from Grimoire: ancestry,
   class, ability values, feats, spells and equipment. The in-play state Foundry
   tracks is kept: current HP, conditions and spent resources. Sync is one-way;
   nothing is written back to Grimoire.
7. **Access.** The import stays GM-only, like the rest of the module. The key
   needs **Read** on `characters` as well as the areas the README already lists,
   and **Test connection** reports whether it has it.

### Consequences

* Good, because every Grimoire sheet imports something useful, and the PF2E and
  SF2E sheets import as playable actors with working items.
* Good, because matching picks by slug reuses the conversion behind ADR-0005 and
  ADR-0006 rather than duplicating item data in the module.
* Good, because the flag makes re-import safe: a level-up updates the actor in
  place and the table keeps its HP and conditions.
* Good, because a new system is one more converter file, with no change to the
  listing, fetching or re-import code.
* Bad, because each converter is tied to one sheet's field names and one Foundry
  system's data model, and either side changing can break it. Both are
  versioned upstream projects that this fork does not control.
* Bad, because the pf2e system normally works out ability modifiers from
  boosts. Setting the sheet's values directly relies on the system's manual
  ability mode, and the converter must check that mode exists in each Foundry
  pf2e version it supports.
* Bad, because the key now needs one more permission, and anyone with the key
  can read every character the GM can, players' included.
* Neutral, because sync is one-way. Changes made in Foundry to the build are
  overwritten by the next import, by design.

### Confirmation

* Unit tests in `integrations/grimoire-foundry/tests/` cover converter selection
  by `schema_ref` and system, the generic converter's biography, slug-then-name
  matching, the unmatched report, and the re-import rule that keeps HP and
  conditions (`node --test integrations/grimoire-foundry/tests/*.mjs`).
* A PF2E character from Grimoire (for example a level 5 champion) imports into a
  pf2e world with its class, feats, spells and equipment as compendium items,
  and its AC, saves and skills match Grimoire's calculated values.
* Re-importing that character after changing its level updates the same actor
  and keeps its current HP.
* A character on a sheet with no converter imports as a generic actor with its
  portrait, token and biography.
* A spec under `docs/openspec/specs/` formalizes these as requirements.

## Pros and Cons of the Options

### Converters in the module, one per Grimoire sheet and Foundry system, with a generic fallback

Described in Decision Outcome.

* Good, because it covers every sheet and goes deep where this fork has the data
  to do it well.
* Good, because it stays plain JavaScript in the module, with no other tool for
  the GM to install.
* Good, because converters can be added one at a time as tables ask for them.
* Bad, because each converter is code to maintain against two moving targets: a
  Grimoire sheet and a Foundry system.
* Bad, because a converter for one Foundry system can only be tested by hand
  against a running world with that system installed.

### Generic actors only

Every character becomes an actor with its portrait and token, and its sheet
written into the biography. No converter knows any game system.

* Good, because it is small, works for every sheet and every Foundry system, and
  cannot break when a system changes its data model.
* Good, because it is a clear step up from today's token-only import.
* Bad, because the actor is not playable. Attacks, saves, spells and items still
  have to be built by hand in Foundry, which is the work the import exists to
  save.
* Bad, because it ignores the slug link to Foundry's compendiums that the PF2E
  and SF2E packs already provide.

### Convert to Pathbuilder JSON

The module (or Grimoire) writes a PF2E-style character as Pathbuilder export
JSON, and an existing Foundry Pathbuilder importer builds the actor.

* Good, because another project maintains the hard part, building a pf2e actor.
* Good, because ADR-0001 already maps between this fork's sheets and the
  Pathbuilder format, in the other direction.
* Bad, because it only works for PF2E-style sheets, so every other sheet still
  needs a separate path.
* Bad, because it depends on an importer that is outside this fork's control. It
  has not been confirmed that it accepts pasted JSON rather than fetching a
  build from Pathbuilder's site.
* Bad, because the Pathbuilder format has no place for the Foundry actor flag, so
  safe re-import would need extra work on top.

## Architecture Diagram

```mermaid
flowchart TD
    GM[GM: Campaign tab in Foundry] -->|list| L["GET /api/characters?campaign_id="]
    GM -->|import one| C["GET /api/characters/:id<br/>data + computed"]
    C --> R{Converter registered for<br/>schema_ref + game.system.id?}
    R -->|pathfinder-2e + pf2e<br/>starfinder-2e + sf2e| P[PF2E / SF2E converter]
    R -->|any other pair| G[Generic converter:<br/>portrait, token, biography]
    P --> M{Pick matches a Foundry<br/>compendium item?<br/>slug, then name}
    M -->|yes| I[Embed compendium item]
    M -->|no| U[Plain item + import report]
    I --> F{Actor with flag<br/>characterId exists?}
    U --> F
    G --> F
    F -->|yes| UP[Update build,<br/>keep HP, conditions, resources]
    F -->|no| CR[Create actor,<br/>set flags.grimoire-foundry.characterId]
```

## More Information

* Current module: `integrations/grimoire-foundry/` (`scripts/api.js`,
  `scripts/importers.js`, `scripts/browser-app.js`).
* Grimoire's character routes and API key permissions are documented in
  Grimoire's `docs/api.md` ("API keys", "Characters").
* ADR-0001 imports Hephaistos characters *into* Grimoire, through the
  Pathbuilder format. ADR-0005 and ADR-0006 define the PF2E and SF2E packs whose
  slug ids make compendium matching possible.
* The module belongs to upstream `grimoire-codex/community-add-ons`. This work
  goes upstream as its own PR, separate from the sheet and content-pack PRs.

### Clarification log

Grilling per `shared-patterns.md § "Grill-First Interrogation Pattern"`. One
round, all recommendations accepted on 2026-12-19:

1. **Approach**: converters per sheet and system with a generic fallback.
   Generic-only and Pathbuilder JSON are recorded as rejected options.
2. **First systems**: `pathfinder-2e` → `pf2e`, then `starfinder-2e` → `sf2e`.
   The starship sheet, Wicked Ones and other Forged in the Dark sheets use the
   generic converter for now.
3. **Re-import**: replace the build from Grimoire, keep HP, conditions and spent
   resources. One-way sync.
4. **Unmatched picks**: a plain item with name and description, listed in the
   import report.
5. **Access**: GM-only, with a key that also has Read on `characters`.
6. **Scope**: added to the fork scope, and shipped upstream as its own PR.
