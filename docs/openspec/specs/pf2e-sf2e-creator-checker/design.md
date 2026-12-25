# Design: PF2E and SF2E Character Creator and Rules Checker

## Context

SPEC-0016 implements ADR-0009. The `pathfinder-2e` and `starfinder-2e` sheets
(SPEC-0003 for SF2E; PF2E is upstream's sheet) already pick catalog entries
and grant through `on_pick`. Grimoire 1.12.0 also accepts `prompts`,
`start_prompt` and `actions`, but this repository's JSON schema and
`docs/character-sheets.md` do not describe them yet. The contract is read from
Grimoire's `schema.py` and `sheetPrompts.ts`. These details matter to the
design:

- An `entry` answer is the entry's own properties plus `_ref`, so
  `answer.klass.progression` reads the class's table.
- A `distribute` answer is `{option: amount}`, so `answer.free.strength` is
  0 or 1.
- An `options` formula may return comma-separated text, so `concat()` builds
  option lists that depend on earlier answers.
- Every `apply` formula reads the sheet as it was when the prompt opened. A
  `grant` may not read a field the same prompt picks; it reads the answer
  instead.
- `count_each`/`sum_each` take a per-row formula, and a nested form's `row` is
  its own row. That is how a feat's `prereq_abilities` list is read inside a
  loop over `feats`.

## Goals / Non-Goals

### Goals
- A player builds a legal 1st-level character without the book open, and
  levels it up with the same guidance.
- The checker catches the common mistakes: boost arithmetic, feats and spells
  above level, missing prerequisites, untrained armor, Bulk and investment.
- Every rule reads pack data, so a regenerated pack keeps the checks right.

### Non-Goals
- Archetypes, dedications and free-archetype variants.
- Proficiency increases from class features ("Expert Spellcaster"). Those are
  left to the player, or to the companion assistant.
- Rolling HP (PF2E HP is fixed per level; the `number` step is a
  confirmation).
- The starship sheet.

## Decisions

### `level == 0` marks an uncreated character

**Choice**: `level` gets `min: 0, default: 0`, and the creator sets it to 1.
**Rationale**: The request names `when: "level == 0"`, and it needs no extra
field. The derived numbers (`default_from`, `computed` and the Rest action) read
`max(1, level)`, so level 0 is only the "not created" marker. Without that, a
character saved before the creator, with the old default of 1 never touched,
would lose a level of HP, a point from every proficiency and its spell slots.
**Alternatives considered**:
- `when: "ref(klass, 'name') == ''"`: it reopens for a sheet filled in by hand
  without a class, and it doesn't match the request.
- A `created` checkbox: one more field for the same thing.

### Boost arithmetic in `apply`, not in computed values

**Choice**: The `create` and `level_up` prompts write plain ability modifiers.
The checker recomputes the expected total.
**Rationale**: The rest of the sheet already reads abilities as fields.
Storing the answers would need a field per source and ability (24 fields),
and Grimoire keeps no answer history.
**Alternatives considered**:
- Per-source boost fields with computed abilities: the abilities would no
  longer be editable by hand, which breaks every existing character.

### Structured creation data, not text parsing in formulas

**Choice**: The packs gain `boost_list`, `free_boosts`, `flaw_list`,
`boost_choices` and `key_options`.
**Rationale**: The text varies. SF2E has an ancestry with one boost and every
other ability listed as a flaw choice, and the formula language can't split
text or count words.

### Lists for `{ability: min}` maps

**Choice**: `prereq_abilities`, `prereq_skills`, `prereq_feats` and
`progression` are `list` properties with columns.
**Rationale**: Content types have no object type. `count_each` and `at` read
lists, and nested `count_each` reads a list held by each row.

### Partial boosts as six checkboxes

**Choice**: `strength_partial` to `charisma_partial`.
**Rationale**: `apply` can `set` a checkbox, but it can't remove a value from
a multiselect. Six booleans keep the remaster's partial-boost rule exact.

### `gear` beside `equipment`

**Choice**: A new `gear` content_list of `item` sits beside the existing free
`equipment` list. Bulk and investment total both.
**Rationale**: Existing characters keep their equipment rows. New gear picked
from the catalog brings structured armor and weapon data for the checker.

### Converter carries everything

**Choice**: `import_pf2e.py` emits every new property (ADR-0009 option A).
**Rationale**: The Foundry fields are at hand where each entry is built. A
`caster` table in the config resolves Foundry's `spellcasting` flag, which
marks the champion as a caster.

## Architecture

```mermaid
sequenceDiagram
    participant P as Player
    participant G as Grimoire
    participant S as Sheet (pathfinder-2e / starfinder-2e)
    participant K as Packs (catalog)
    P->>G: open new character
    G->>S: start_prompt when level == 0
    S->>G: create prompt (paged)
    G->>K: entry steps (ancestry, heritage, background, class, feats, spells)
    K-->>G: entry answers (props + _ref)
    P->>G: boosts (distribute), skills (choose)
    G->>S: apply: pick → on_pick grants; set abilities; set level = 1
    loop each validator
        S->>S: computed helpers (ref, count_each, at, sum_qty)
        S-->>G: warning / error messages
    end
    P->>G: action level_up
    G->>S: level_up prompt; apply: level + 1, grant progression row features
```

```mermaid
flowchart LR
    subgraph Pack enrichment
      A[ancestry: boost_list, free_boosts, flaw_list]
      B[background: boost_choices, free_boosts]
      C[class: key_options, caster, *_weapons, progression]
      F[feat: prereq_level, prereq_abilities, prereq_skills, prereq_feats]
      SP[spell: tradition_list, kind]
      I[item: bulk_value, ac_bonus, dex_cap, categories, traits, grade]
    end
    A & B --> CR[create prompt]
    C --> CR & LU[level_up prompt] & CH[checker]
    F & SP & I --> CH
```

## Risks / Trade-offs

- **The prompts depend on Grimoire 1.12.0.** Older Grimoire refuses the sheet
  at install. → Set `grimoire_min_version` and state it in both READMEs.
- **Level-0 default.** A character saved without ever touching `level`
  shows the creator once. → The creator can be put aside, and setting a level
  by hand stops it opening.
- **The prerequisite parser misses clauses.** → It never guesses, an unparsed
  clause stays as text, and the run summary prints the count.
- **Formula size.** The skill rules list 16-18 skills each. → They are
  generated by a script, and stay far under the 20,000-character formula limit.
- **Feat-slot counts warn on legal builds.** Heritages and features can grant
  feats. → Warnings only, and the skill count allows one extra for the
  background.

## Migration Plan

1. Schema and docs, then both sheets, with the new properties declared and
   the prompts, actions and validators added. Versions go to 1.2.0, and the
   index is rebuilt.
2. The converter, then all eight packs regenerated, with versions bumped and
   the index rebuilt.
3. An upstream PR for the sheet change, stripped of fork-only files.

Rollback is a revert of each PR. Characters keep their stored values.

## Open Questions

- Should `level_up` also raise class proficiencies (saves, spell DC) from a
  structured progression column? Foundry stores those increases only as
  feature text today.
- Should the SF2E sheet offer SF2E-specific actions (such as recharging
  batteries) once the packs carry item usage data?
