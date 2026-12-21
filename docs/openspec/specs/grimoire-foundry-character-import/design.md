# Design: Grimoire Character Import into Foundry Actors

## Context

`integrations/grimoire-foundry` is a plain-JavaScript Foundry module, with no
build step, that supports Foundry v12 to v14. It reads Grimoire through
`GrimoireClient` (`scripts/api.js`) with a read-only API key held in a
`client`-scoped setting. The Campaign tab (`scripts/browser-app.js`,
`loadCampaign`) lists campaign members that have a token. `characterForm`
reuses `actorForm`, which puts only the token image on a new or chosen actor
(`scripts/importers.js`, `applyToken`). Nothing links an actor to a Grimoire
character.

ADR-0008 decides to import the character itself, with a converter for each
pair of Grimoire sheet and Foundry system and a generic fallback. This design
says how. SPEC-0017 holds the requirements.

Facts that shaped it:

- **The sheets.** `pathfinder-2e` and `starfinder-2e` share one field shape:
  - ability modifiers (not scores) in `strength` … `charisma`;
  - proficiency selects worth 0/2/4/6/8 whose defaults come from the class;
  - skills in four multiselects plus two lore slots;
  - `strikes` and `equipment` as plain `list` rows;
  - `spells`, `feats` and `features` as catalog picks stored as
    `{_ref, _source, _per}`.
  SPEC-0016 (creator and checker) adds fields to both sheets, but it renames
  none of these.
- **The API.** `GET /api/characters/:id` returns `data`, `computed` and
  `entries`, the resolved catalog entries, so a pick's name is available
  without a second request.
- **The systems.** The `pf2e` and `sf2e` systems come from one codebase. sf2e
  1.7.2 requires Foundry v14. Its compendiums include `ancestries`,
  `heritages`, `backgrounds`, `classes`, `class-features`, `feats`, `spells`
  and `equipment`. A character's attributes can be entered directly when
  `system.build.attributes.manual` is true. Saves, Perception, AC and max HP
  are derived from the ancestry and class items.

## Goals / Non-Goals

### Goals

- Every Grimoire character imports into any Foundry system as an actor with
  art and a readable biography.
- PF2E and SF2E characters import as playable actors built from the system's
  own compendium items.
- A stable link from actor to Grimoire character, which later work such as the
  roll relay can rely on.
- Re-importing is safe: it updates the build without losing play state, except
  after a level-up.

### Non-Goals

- Writing anything back to Grimoire. Syncing HP back would be its own ADR.
- Starting rolls from Grimoire. That is its own ADR, built on the link.
- Bulk "update all linked characters".
- Dedicated converters for any other sheet, including the starship sheet.
- Matching Grimoire accounts to Foundry users.
- Rebuilding pf2e's attribute boosts from the sheet.

## Decisions

### Converter registry keyed by sheet and system

**Choice**: a map from `"<schema_ref>|<system id>"` to a converter module with
a `convert(character, schema, context)` function that returns actor data,
items and a report. The generic converter is the default.
**Rationale**: ADR-0008's own consequence: adding a system is one file and one
line.
**Alternatives considered**:
- Detect the system from the sheet's content: fragile, and it hides which pairs
  are supported.

### Derive what the system derives, and report differences

**Choice**: set level, ability modifiers (manual mode), and skill and lore
ranks from the sheet. Let pf2e derive saves, Perception, AC, class DC and max
HP from its items, then list differences from Grimoire's `computed` values in
the report.
**Rationale**: forcing derived values fights the system. Its rule elements
would overwrite them or stack on top. A difference usually points at an
unmatched pick or a sheet override, and that is what the GM needs to see.
This refines ADR-0008's wording that "HP and proficiencies are set from the
sheet", as agreed in the clarification log.
**Alternatives considered**:
- Override each value with modifiers: hides the real cause, and breaks when the
  system changes how it derives them.

### Slug first, then name

**Choice**: match `_ref` against the compendium item's `system.slug`, or the
slug of its name. Then try the resolved entry name, case-insensitively.
Compendium indexes are loaded once per import with only `name`, `type` and
`system.slug`.
**Rationale**: the packs' ids are slugs of Foundry item names (SPEC-0002), so
slugs hit almost always. The name catches entries renamed in a later Foundry
release.

### Mark imported items, replace only those

**Choice**: every embedded item gets `flags.grimoire-foundry.imported: true`.
A re-import deletes the marked items and creates the new build, in one
`updateEmbeddedDocuments` / `deleteEmbeddedDocuments` / `createEmbeddedDocuments`
sequence. Before that, it takes a snapshot of the actor so it can be restored if
a step fails.
**Rationale**: a GM's own effects and items survive, and nothing needs a diff
of item contents.

### Play state: first import and level-up take Grimoire's

**Choice**: the play state is current and temporary HP, conditions (with
values), hero points, and dying, wounded and doomed. On creation, and whenever
Grimoire's level is higher than the actor's, it comes from Grimoire. Otherwise
Foundry's is kept.
**Rationale**: the table tracks the play state in Foundry during a session. A
higher level means the player leveled up in Grimoire between sessions, so
Grimoire's numbers are the fresh ones.

### Spellcasting entry inferred from the sheet

**Choice**: one entry named after the class, with the sheet's tradition,
proficiency and slot totals. It is prepared if any spell is ticked prepared,
and spontaneous otherwise. The guess is noted in the report.
**Rationale**: the sheet does not record the casting type. One entry covers the
common case, and the GM can change the type in two clicks.

### Link only, one actor per character

**Choice**: `flags.grimoire-foundry.characterId` on the actor. Finding the
linked actor is `game.actors.find(a => a.getFlag(...) === id)`. "Link only"
sets the flag and nothing else. Linking a character to a new actor clears the
flag on the old one.
**Rationale**: a world flag needs no extra storage, it survives export and
import of the actor, and it is the one thing the roll relay needs.

### Biography as escaped HTML

**Choice**: the generic converter builds the biography with DOM APIs
(`textContent`) and serializes it. Values are never concatenated into HTML.
**Rationale**: character data is written by players. A biography is rendered
as HTML in Foundry, so unescaped values would be stored XSS against the GM.

## Architecture

```mermaid
sequenceDiagram
    actor GM
    participant UI as Campaign tab (browser-app.js)
    participant API as GrimoireClient (api.js)
    participant G as Grimoire
    participant R as Converter registry
    participant C as Converter (PF2E/SF2E or Generic)
    participant F as Foundry (actors, compendiums)

    GM->>UI: open Campaign tab
    UI->>API: GET /api/characters?campaign_id=
    API->>G: X-API-Key (Read)
    G-->>UI: characters (name, schema_ref, portrait)
    GM->>UI: Import (Owner?, Link only?)
    alt Link only
        UI->>F: set flags.grimoire-foundry.characterId on chosen actor
    else Import
        UI->>API: GET /api/characters/:id (+ schema, portrait)
        UI->>R: pick by schema_ref + game.system.id
        R->>C: convert(character)
        C->>F: compendium index lookups (slug, then name)
        C-->>UI: actor data, items, report
        UI->>F: create actor, or update linked actor (keep play state unless level rose)
        UI-->>GM: import report (+ whisper to GMs)
    end
```

```mermaid
flowchart LR
    subgraph module [grimoire-foundry]
      A[api.js] --> B[browser-app.js]
      B --> I[importers.js]
      I --> RG[characters/registry.js]
      RG --> GEN[characters/generic.js]
      RG --> P2[characters/pf2e.js]
      P2 --> MATCH[characters/match.js]
      P2 --> PS[characters/play-state.js]
    end
    P2 -. sf2e reuses .-> P2
```

## Risks / Trade-offs

- **Sheet or system changes break a converter** → field names live in one
  table per converter. Runtime checks fall back to the generic converter with a
  warning, and unit tests pin the sheet fields against the sheet JSON files in
  this repo.
- **sf2e needs Foundry v14, while the module supports v12 and later** → the
  SF2E converter applies only when the `sf2e` system is active, which already
  implies v14. Other worlds are unaffected.
- **Manual attribute mode** hides pf2e's boost tracking → this is accepted by
  ADR-0008, and the GM can switch the actor back to boosts in Foundry.
- **Inferred spellcasting type can be wrong** → the report names the guess.
- **A key that reads `characters` reads every character the GM can see** → this
  is documented in the README, as ADR-0008 records. The key stays read-only.
- **A large party makes a slow compendium index load** → indexes are loaded
  once per import and limited to the fields the matching needs.

## Migration Plan

Additive. Existing worlds keep their token-only actors. Importing a character
whose actor was made by the old token import creates a new actor, unless the GM
uses Link only on the old one first. The README's "Connect" step adds Read on
`characters`. `module.json` gets a minor version bump.

## Open Questions

- Should the report's whispered chat message be optional, through a module
  setting? It is assumed on for now.
- Where should the PF2E sheet's lore slots go if SPEC-0016 changes them to a
  list? Revisit when SPEC-0016 lands.

## Clarification log

Grilling per `shared-patterns.md § "Grill-First Interrogation Pattern"`. One
round on 2026-12-20:

1. **Play state on first import**: take it from Grimoire. On re-import keep
   Foundry's, *unless the Grimoire level is higher*, which means a level-up, in
   which case take Grimoire's (the user's addition).
2. **Derived values**: set level, ability modifiers and skill and lore ranks.
   Let the system derive saves, Perception, AC and max HP, and report
   differences. Accepted.
3. **Spells**: one inferred spellcasting entry, flagged in the report.
   Accepted.
4. **Equipment and Strikes**: match rows by name. A Strike adds its weapon if
   it is missing, and a custom Strike is reported, not faked. Accepted.
5. **Ownership**: an optional Owner dropdown, with no automatic account
   matching. Accepted.
6. **Link only**: added, as the foundation for the roll relay. Accepted.
7. **Versions**: current pf2e and sf2e releases, checked at runtime, falling
   back to generic. Accepted.
8. **Bulk update**: out of scope. Accepted.
9. **Call graphs**: none. Most of the scope isn't built yet.
