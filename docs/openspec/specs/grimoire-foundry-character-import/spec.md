---
status: draft
date: 2026-12-20
implements: [ADR-0008]
requires: [SPEC-0002, SPEC-0003]
---

# SPEC-0017: Grimoire Character Import into Foundry Actors

## Graph Edges

- **Implements:** [ADR-0008](../../../adrs/ADR-0008-import-grimoire-characters-into-foundry-actors.md) — Grimoire characters become Foundry actors through a converter for each sheet and system, with a generic fallback
- **Requires:** [SPEC-0002](../content-packs/spec.md) — the packs' entry ids are slugs of Foundry item names, which is what compendium matching relies on
- **Requires:** [SPEC-0003](../starfinder-2e/spec.md) — the `starfinder-2e` sheet whose fields the SF2E converter reads

## Overview

The `grimoire-foundry` module (`integrations/grimoire-foundry/`) imports maps,
tokens and audio from Grimoire into Foundry VTT. For a campaign's characters it
imports only the token image. This spec makes it import the character itself,
per ADR-0008:

- Every Grimoire sheet imports as an actor with its portrait, token and a
  biography written from the sheet.
- `pathfinder-2e` sheets import into the `pf2e` system, and `starfinder-2e`
  sheets into the `sf2e` system, as playable actors built from the system's
  own compendium items.

The actor keeps the Grimoire character's id in a flag. That flag makes
re-import safe, and it is the link later work builds on, such as starting rolls
in Foundry from Grimoire.

Sync is one-way: Grimoire to Foundry. Nothing is written back to Grimoire, and
the API key stays read-only.

## Requirements

### Requirement: Character Listing

The Campaign tab MUST list the selected campaign's characters from
`GET /api/characters?campaign_id=`, including characters with no token. Each
listed character MUST show its name, its portrait when it has one, and its
sheet's name (`schema_name`). The tab SHOULD NOT also list campaign members
that have a character listed, so a character appears once. It MAY show a
character's `status` (`retired`, `dead`) as a label.

A member's token image MUST stay importable from the character's import form.

#### Scenario: Campaign with characters

- **WHEN** the GM opens the Campaign tab for a campaign holding three
  characters, one without a token
- **THEN** all three are listed with their names, portraits and sheet names

#### Scenario: Key without character access

- **WHEN** the API key has no Read on `characters`
- **THEN** the Campaign tab still lists the campaign's maps, tokens and audio,
  and it shows a hint naming the missing permission instead of the characters

### Requirement: Converter Registry

The module MUST choose a converter by the pair of the character's
`schema_ref` and Foundry's `game.system.id`. It MUST register these
converters:

| `schema_ref` | `game.system.id` | Converter |
|---|---|---|
| `pathfinder-2e` | `pf2e` | PF2E |
| `starfinder-2e` | `sf2e` | SF2E, sharing the PF2E converter's code |
| any other | any | Generic |

Adding a converter MUST need only a new converter module and one registry
entry, with no change to listing, fetching, linking or re-import code.

#### Scenario: Dedicated converter

- **WHEN** the GM imports a `starfinder-2e` character into an `sf2e` world
- **THEN** the SF2E converter builds the actor

#### Scenario: No converter for the pair

- **WHEN** the GM imports a `starfinder-2e-starship` character, or a
  `pathfinder-2e` character into a world that is not `pf2e`
- **THEN** the generic converter builds the actor

### Requirement: Generic Converter

The generic converter MUST create an actor of the system's default actor type,
as `applyToken` chooses it today. It MUST set the actor's portrait from
`GET /api/characters/:id/portrait` and its prototype token from the campaign
token, when each exists. It MUST write the sheet into the actor's biography:

- every field with a value, labelled with the field's label from
  `GET /api/characters/schemas/:schema_id`;
- every computed value, labelled the same way;
- `list` fields as tables, and catalog picks by entry name.

It MUST escape every value written into the biography as text. Values from
Grimoire MUST NOT be inserted as HTML.

The generic converter MUST write the biography to the path the system uses for
it when that path is known (`system.details.biography.value` in pf2e and sf2e,
`system.biography` or `system.description` elsewhere). Otherwise it MUST write
the biography to a journal entry linked from the actor.

#### Scenario: Wicked Ones character

- **WHEN** the GM imports a `wicked-ones` character into a world whose system
  has no converter
- **THEN** an actor is created with the character's portrait and token, and its
  biography lists the sheet's filled-in fields under their labels

#### Scenario: Markup in a field

- **WHEN** a character's notes field holds `<img src=x onerror=alert(1)>`
- **THEN** the biography shows that text literally and runs no script

### Requirement: PF2E and SF2E Build

The PF2E and SF2E converters MUST create a `character` actor and build it from
the system's compendium items in this order: ancestry, heritage, background,
class, then class features, feats, spells and equipment.

They MUST set from the sheet:

- the level (`level`);
- the ability modifiers (`strength` … `charisma`), with the actor in the
  system's manual attribute mode (`system.build.attributes.manual`);
- the skill ranks, from `skills_trained`, `skills_expert`, `skills_master` and
  `skills_legendary`;
- the lores, from `lore_1_name`/`lore_1_prof` and `lore_2_name`/`lore_2_prof`,
  as lore items.

They MUST leave to the system the values it derives from its items: saves,
Perception, AC, class DC and maximum HP. After the build they MUST compare
those with Grimoire's `computed` values and list every difference in the
import report.

#### Scenario: Level 5 champion

- **WHEN** the GM imports a level 5 `pathfinder-2e` champion into a `pf2e`
  world
- **THEN** the actor has the champion class, its ancestry, heritage and
  background, its feats and spells as compendium items, and the sheet's ability
  modifiers and skill ranks

#### Scenario: Derived value differs

- **WHEN** the sheet's Fortitude is +12 and the built actor's is +11
- **THEN** the actor keeps +11, and the import report lists Fortitude with both
  values

### Requirement: Compendium Matching

A catalog pick (`{_ref, _source}`) MUST be matched against the system's
compendium items of the matching kind, first by slug (`_ref` against the
item's `system.slug`, or the slug of its name when that is empty) and then by
name (the pick's resolved entry name from the character's `entries`, compared
case-insensitively). A `list` row (equipment and Strikes) MUST be matched by
name only.

The matched compendium item MUST be embedded as a copy, keeping its source id
so the system can trace it.

#### Scenario: Slug match

- **WHEN** the sheet's ancestry is `{_ref: "android", _source: "sf2e-player-core"}`
- **THEN** the actor gets the Android ancestry from the sf2e `ancestries`
  compendium

#### Scenario: Name fallback

- **WHEN** a feat's `_ref` matches no slug but its name matches a compendium
  feat
- **THEN** that feat is embedded

### Requirement: Unmatched Picks

A pick or row with no compendium match MUST NOT be dropped. It MUST become a
plain item of the closest kind, named after the entry and carrying its
description, and it MUST be listed in the import report. A custom Strike with
no matching weapon MUST be listed in the report and MUST NOT create a weapon.

#### Scenario: Homebrew feat

- **WHEN** a feat was entered freeform in Grimoire
- **THEN** the actor gets a feat item with that name and description, and the
  report lists it as unmatched

### Requirement: Spellcasting

When the sheet's `is_caster` is set, the converter MUST create one spellcasting
entry:

- named after the class;
- with the sheet's `spell_tradition` and spell proficiency (`spell_prof`);
- with slots per rank from `slots_N_total`;
- prepared when any spell has `prepared` ticked, spontaneous otherwise.

The report MUST say which preparation type was chosen and that it was inferred.
The sheet's spells MUST be placed in that entry.

#### Scenario: Spontaneous caster

- **WHEN** a caster's spells have no `prepared` ticks
- **THEN** the actor has one spontaneous spellcasting entry holding them, and
  the report says the type was inferred

### Requirement: Equipment and Strikes

Each `equipment` row MUST become an item matched by name in the system's
`equipment` compendium, with the row's quantity. A Strike row whose weapon is
not already among the equipment MUST add the matched weapon.

#### Scenario: Weapon only in Strikes

- **WHEN** a Strike names a weapon that is not in the equipment list
- **THEN** the matched weapon is added to the actor, and Foundry builds the
  Strike from it

### Requirement: Play State

On the first import, the actor MUST take these from Grimoire: current HP
(`hp_current`), temporary HP (`hp_temp`), conditions (`conditions`, with
values from `condition_values`), hero points, and `dying`, `wounded` and
`doomed`.

On a re-import, the actor MUST keep Foundry's play state, unless the
character's Grimoire level is higher than the actor's level. Then it MUST take
the play state from Grimoire, because a higher level means the character
leveled up in Grimoire.

#### Scenario: Re-import at the same level

- **WHEN** an actor at 14 of 40 HP is re-imported and Grimoire shows the same
  level and 40 HP
- **THEN** the actor keeps 14 HP and its conditions

#### Scenario: Re-import after a level-up

- **WHEN** a level 4 actor is re-imported and Grimoire shows level 5
- **THEN** the build is replaced, and HP, conditions and resources are taken
  from Grimoire

### Requirement: Actor Link

Every import MUST store the Grimoire character's id in the actor's
`flags.grimoire-foundry.characterId`. Importing a character that already has a
linked actor in the world MUST update that actor and MUST NOT create a second
one.

The import form MUST offer a **Link only** choice. It sets the flag on an
existing actor the GM chooses, and changes nothing else on that actor. A
character MUST be linked to at most one actor in a world. Linking it again MUST
move the link and say so.

#### Scenario: Link a hand-built actor

- **WHEN** the GM chooses Link only and an existing actor
- **THEN** the actor gets the flag and its items, values and art are unchanged

#### Scenario: Re-import finds the actor

- **WHEN** the GM imports a character that is linked to an actor
- **THEN** that actor is updated in place

### Requirement: Re-import Replaces the Build

A re-import MUST replace the build from Grimoire: ancestry, heritage,
background, class, ability modifiers, level, skill and lore ranks, feats,
spells, spellcasting entries and equipment. It MUST remove only the items an
earlier import created, marked with `flags.grimoire-foundry.imported`. Items the
GM added in Foundry MUST be kept.

#### Scenario: GM-added effect survives

- **WHEN** the GM added an effect item in Foundry and then re-imports
- **THEN** the effect is still on the actor

### Requirement: Ownership

The import form MUST offer an optional **Owner**, from the world's users and
empty by default. When one is chosen, that user MUST get Owner permission on
the actor. The module MUST NOT match Grimoire accounts to Foundry users on its
own.

#### Scenario: No owner chosen

- **WHEN** the GM imports with Owner left empty
- **THEN** the actor has default permissions

### Requirement: Import Report

Every PF2E or SF2E import MUST end with a report listing unmatched picks and
rows, derived values that differ from Grimoire's, and inferred choices. The
report MUST be shown to the GM, and SHOULD also be posted as a whispered chat
message to GMs, so it is not lost when the window closes.

#### Scenario: Clean import

- **WHEN** every pick matches and no value differs
- **THEN** the report says so in one line

### Requirement: System Version Checks

The PF2E and SF2E converters MUST check at runtime for what they depend on,
including the manual attribute mode and the compendiums they search. When a
check fails, the import MUST fall back to the generic converter and warn the
GM, naming what was missing. The module MUST NOT require the pf2e or sf2e
system to be installed.

#### Scenario: Older system

- **WHEN** the world's sf2e version lacks a compendium the converter needs
- **THEN** the character imports through the generic converter with a warning

### Requirement: Access

The import MUST stay GM-only, like the rest of the module. The API key MUST
need only **Read**, now on `characters` as well as the areas the README lists.
**Test connection** MUST check `characters` and report whether the key can read
it. The module MUST NOT write to Grimoire.

#### Scenario: Test connection

- **WHEN** the GM runs Test connection with a key lacking `characters`
- **THEN** the result names `characters` as unreadable, and the other checks
  still pass

### Requirement: Error Handling Standards

All error-producing operations MUST follow structured error handling:

- Errors MUST be wrapped with contextual information at each layer boundary
  (e.g., "failed to import Vex: compendium lookup failed: pack sf2e.feats not
  found")
- Sentinel errors MUST be defined for domain-specific failure modes that callers
  need to distinguish programmatically (the module's `GrimoireError` codes)
- Silent error swallowing MUST NOT occur — every error MUST be either returned to
  the caller, logged with sufficient context, or explicitly handled with a
  documented reason for suppression
- Structured logging MUST be used for error reporting (key-value pairs, not
  string interpolation)

A failed import MUST NOT leave a half-built new actor behind. A failed
re-import MUST leave the actor as it was before the import started.

#### Scenario: Compendium missing mid-build

- **WHEN** a compendium lookup fails while building a new actor
- **THEN** no actor is left in the world, and the GM sees an error naming the
  character and the missing compendium

## Security Requirements

The module is a client of Grimoire's HTTP API, running in the GM's browser. It
defines no endpoints of its own.

- **Authentication**: every request sends the API key in `X-API-Key` with
  `credentials: "omit"`, as `scripts/api.js` does today. The key stays in a
  `client`-scoped setting and is never stored in the world or sent to players.
  The key MUST need only Read. No endpoint is public: every call this spec adds
  is Auth: Required.

  | Method | Path | Auth | Use |
  |---|---|---|---|
  | GET | `/api/characters?campaign_id=` | Required | List a campaign's characters |
  | GET | `/api/characters/:id` | Required | One character's `data`, `computed` and `entries` |
  | GET | `/api/characters/:id/portrait` | Required | Portrait image |
  | GET | `/api/characters/schemas/:schema_id` | Required | Field labels for the generic converter |

- **Rate limiting**: Grimoire limits failed key attempts per address, and a
  working key is never limited. The module MUST NOT retry a `401` or `403`
  automatically, so a bad key cannot exhaust the address's allowance.
- **Security headers**: not applicable; the module serves no pages. Content
  from Grimoire MUST be escaped as text before it reaches the DOM or a Foundry
  document, per Requirement "Generic Converter".
- **Request body size limits**: the module sends no request bodies. It SHOULD
  ignore a character response over 4 MiB, twice Grimoire's sheet document
  limit, and report it as an error.
- **CSRF protection**: not applicable. Requests carry no cookies
  (`credentials: "omit"`), and the module changes nothing on Grimoire.
- **Redirect validation**: the server address goes through `normalizeUrl`,
  which accepts only `http:` and `https:`. Portrait and token paths MUST be
  built from the configured server address and ids from the API, never taken
  as full URLs from response data.

## Accessibility Requirements

This spec involves user-facing UI. The following are MANDATORY for every UI component this spec produces, per WCAG 2.1 AA:

- **WCAG 2.1 AA compliance** — the minimum conformance target
- **ARIA landmarks** — `role="banner"`, `role="navigation"`, `role="main"`, `role="contentinfo"` on page-structure elements
- **`aria-label` on icon-only controls** — every button or link with no visible text label
- **`aria-live` regions for dynamic content** — `polite` for routine updates, `assertive` for critical status changes (HTMX swaps, auto-refresh panels, real-time status)
- **Keyboard navigation** — logical tab order, Enter/Space activation, Escape to dismiss, arrow keys within composite widgets
- **Focus management in modals and dialogs** — trap focus while open, move focus to the first focusable element on open, return it to the trigger on close

The full checklist behind each line is the SDD plugin's `references/accessibility-requirements.md`; this section is the normative summary and is not expanded inline.
