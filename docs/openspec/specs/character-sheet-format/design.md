# Design: Character Sheet Format

## Context

This repository publishes community add-ons for Grimoire, a self-hosted TTRPG
library manager. Thirteen character sheets exist today (`dnd-5e-2024`,
`pathfinder-2e`, `draw-steel`, `cairn`, ...). Their format is documented in
[`docs/character-sheets.md`](../../../character-sheets.md), constrained by
[`schema/character-sheet.schema.json`](../../../../schema/character-sheet.schema.json),
and checked by `scripts/build_index.py` and the `grimoire-contract` CI job,
which runs Grimoire `main`'s own sheet validator against this repo.

[SPEC-0001](spec.md) records that format as built, so the next sheet
(Starfinder 2E) is written against stated requirements rather than reverse
engineered from `pathfinder-2e.json`. Grimoire itself - the parser, renderer
and install-time validator - lives in another repository; this spec governs the
documents this repository publishes and the checks it runs on them.

Discovery facts this design rests on:

- The schema requires `id`, `name`, `version` and `fields`; the prose reference
  calls `version` optional. The repository is stricter, and the spec follows
  the schema.
- `build_index.py` does structural checks only (schema, id/directory match,
  select options, licence attribution, sidecar resolution, mobile CSS without
  mobile HTML). Formula parsing, layout tag allowlists and CSS filtering happen
  in Grimoire, so they are enforced here only through the contract job.

## Goals / Non-Goals

### Goals

- State the sheet format's rules as testable requirements, game-agnostically.
- Make the cross-cutting design rules explicit (nothing executes, nothing
  computed is stored, everything automatic is overridable, works with no
  content).
- Give game-specific specs (Starfinder 2E first) a base to `require`.

### Non-Goals

- Restating every field type, function and CSS property: the reference doc
  remains the exhaustive list, and the spec points at it.
- Specifying Grimoire's renderer or validator internals.
- Any one game's fields, formulas or layout (those go in per-game specs).
- Content packs (SPEC-0002).

## Decisions

### Declarative document, interpreted - never executed

**Choice**: A sheet is JSON data plus a restricted HTML template and a filtered
stylesheet. Formulas are parsed by a hand-written parser, layouts become a
component tree, and CSS is filtered and scoped.
**Rationale**: Sheets install per user with no admin approval, so a sheet must
be unable to run code, forge UI or reach the network. Interpretation is what
makes per-user install safe.
**Alternatives considered**:
- JavaScript per sheet: maximal flexibility, but unsafe without a sandbox and
  would require admin approval, defeating per-user install.
- A templating engine (Jinja/Handlebars): still an execution surface, and still
  needs output sanitising.

### A closed formula language

**Choice**: One expression grammar for every formula context, with a fixed
function set. Missing capabilities are added to Grimoire for all games.
**Rationale**: A closed set is validatable at install and portable between
Grimoire versions; "nothing in the engine is about one game" keeps the engine
small. The cost is verbosity: PF2E's skill formulas repeat a four-level
`contains()` ternary per skill (`pathfinder-2e.json:1611-1672`).
**Alternatives considered**:
- User-defined functions or lookup tables: would remove the repetition but
  expand the validator's job; not available today, and adding them is a
  Grimoire change, not a sheet change.

### Computed values never stored; defaults overridable

**Choice**: Computed values are recalculated on every read and can be
overridden; values a pick supplies are `default_from` fields.
**Rationale**: A formula fix reaches every existing character without migration,
and the table - not the sheet - is the authority on house rules and edge cases.
**Alternatives considered**:
- Storing derived values: needs migrations on every formula fix.
- Hard validation: blocks saving mid-edit and overrides tables' house rules.

### References, not copies

**Choice**: Catalog picks store `{_ref, _source, _per}`.
**Rationale**: Errata in a pack reach every character. The cost is that entry
ids become permanent public identifiers (SPEC-0002 "Pack-Wide Unique Permanent
Ids").

### Every repository sheet ships a phone layout

**Choice**: A separate `<id>.mobile.html` in the same language, reorganised
rather than reduced.
**Rationale**: A printed-sheet layout squeezed onto a phone is unusable;
responsive CSS alone cannot regroup content into tabs. The cost is two layouts
to keep in step, which "Phone Layout" makes a stated obligation.

### Security section adapted, not dropped

**Choice**: The spec template's six HTTP security topics are kept as headings,
each stating that the capability has no HTTP surface and naming the
format-level control that plays the same role (render containment, size limits,
no forms, URL scheme restriction).
**Rationale**: Keeps the topics visible, and records the real security
boundary of a sheet, which is content containment rather than transport.

## Architecture

How a sheet travels from this repository to a character:

```mermaid
flowchart LR
    subgraph repo["community-add-ons (this repo)"]
        J["&lt;id&gt;.json<br/>fields, computed,<br/>content_types, validators"]
        H["&lt;id&gt;.html / .css"]
        M["&lt;id&gt;.mobile.html / .css"]
        B["scripts/build_index.py<br/>schema + structural checks"]
        I["character-sheets/index.json<br/>sha256 per file"]
        J --> B
        H --> B
        M --> B
        B --> I
    end
    subgraph ci["CI (validate.yml)"]
        C1["build_index.py --check"]
        C2["grimoire-contract<br/>Grimoire main validator"]
    end
    subgraph grimoire["Grimoire"]
        V["Install-time validation<br/>formula parse, tag/CSS allowlists,<br/>name resolution, limits"]
        R["Renderer<br/>computed passes, default_from,<br/>on_pick, validators"]
        CH[("Character<br/>stored fields + refs")]
    end
    I --> C1
    repo --> C2
    I -->|user installs| V
    V --> R
    R <--> CH
```

Data model of a sheet and what a character stores:

```mermaid
erDiagram
    SHEET ||--o{ FIELD : declares
    SHEET ||--o{ COMPUTED : declares
    SHEET ||--o{ VALIDATOR : declares
    SHEET ||--o{ CONTENT_TYPE : declares
    CONTENT_TYPE ||--o{ PROPERTY : declares
    FIELD }o--o| CONTENT_TYPE : "content_ref / content_list picks from"
    FIELD ||--o{ ON_PICK_RULE : "content_ref carries"
    CHARACTER }o--|| SHEET : "stored against sheet id"
    CHARACTER ||--o{ FIELD_VALUE : stores
    FIELD_VALUE }o--o{ ENTRY_REF : "catalog picks store _ref, never a copy"
```

## Risks / Trade-offs

- **The build cannot catch what only Grimoire validates** (formulas, tags, CSS)
  → the `grimoire-contract` job loads every sheet through Grimoire's validator;
  authors also paste the sheet into Grimoire before opening a PR.
- **The contract job tracks Grimoire `main`** → a sheet PR can fail because
  Grimoire changed. Accepted: it surfaces incompatibility before users hit it.
- **Desktop and phone layouts drift apart** → "Phone Layout" requires every
  regular-layout value to appear in the phone one; reviewers check both files.
- **Formula verbosity** (no functions or lookup tables) → accepted; long ternary
  chains are the documented pattern until Grimoire adds a general capability.
- **Accessibility obligations are new** → the existing thirteen sheets have not
  been audited against the accessibility section (see Open Questions).

## Migration Plan

None: the spec describes the existing format. Existing sheets already meet
every requirement except possibly the accessibility section, which is tracked
as an open question rather than a blocking migration.

## Open Questions

- How much of the accessibility section can a sheet author control, given that
  `g-` directives render Grimoire's own controls? The likely split is: sheet
  authors own `aria-label` on icon-only content and logical reading order;
  Grimoire owns control semantics, focus and keyboard handling. Confirm, then
  audit the existing sheets.
- Should the prose reference say `version` is required, to match the schema?

## Clarification Log

Grilling per `shared-patterns.md § "Grill-First Interrogation Pattern"`, one
round, shared with SPEC-0002:

1. **Stance** - describe as built, or also require the gaps discovery found?
   → *As built, plus gap fixes.* (No sheet-format gap required a new MUST; the
   gap fixes land in SPEC-0002.)
2. **Starfinder 2E scope** - inside these specs or separate? → *A separate
   SF2E spec later*, which `requires` SPEC-0001 and SPEC-0002.
3. **Importer structure** (SPEC-0002) → *Left per pack.*
4. **Call graphs** → *No*; the format is data that Grimoire interprets.
