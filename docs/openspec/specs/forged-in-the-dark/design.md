# Design: Forged in the Dark Character Sheet and SRD Abilities Pack

## Context

[ADR-0004](../../../adrs/ADR-0004-add-forged-in-the-dark-and-dungeon-world-systems.md)
widens this fork past Starfinder 2E. Its first step is a sheet for the
Forged in the Dark engine, which Wicked Ones and Valiant Ones then copy.
Grimoire has no sheet inheritance, so this "base" is a pattern the later
sheets copy, not a dependency they load at run time.

One Seven Design's [licensing page](https://bladesinthedark.com/node/33)
covers only the SRD, under CC BY 3.0 Unported. It requires a fixed
attribution, and it forbids the Blades name in a product title. The SRD's
text is also on GitHub as
[`amazingrando/blades-in-the-dark-srd-content`](https://github.com/amazingrando/blades-in-the-dark-srd-content),
which the licensing page links to.

A reading of that SRD text on 2026-12-07 found the engine rules, a generic
playbook template, about 40 generic special abilities, 8 trauma conditions
and 7 vice types. It found no specific playbooks, no heritages and no
standard item list. Some sections still hold `@TODO` placeholders. About 60%
of the file was read word for word. The remainder still has to be checked
during implementation (see Open Questions).

## Goals / Non-Goals

### Goals

- A sheet that any Forged in the Dark player can use, whichever playbook the
  core book gives them.
- An engine layout clean enough that `wicked-ones` copies it with renames,
  not a redesign.
- A pack holding the one part of the SRD that is a catalog: the generic
  special abilities.
- Licence compliance that a reviewer can check against the source page.

### Non-Goals

- The crew sheet (crew type, rep, heat, tier, claims, upgrades, cohorts). It
  is a later spec and a separate sheet.
- Playbooks, heritages, items or anything else from the core book outside the
  SRD.
- Rolling dice, position and effect, or clocks shared at the table. These are
  procedure, which SPEC-0001 "Record and Arithmetic, Not Procedure" excludes.
- A generator for Forged in the Dark sheets. ADR-0004 rejected it for now.

## Decisions

### Playbook as free text, abilities as a freeform catalog list

**Choice**: `playbook` is a `text` field. `abilities` is a `content_list` of
the pack's `ability` entries, with `allow_freeform` set.

**Rationale**: The SRD defines no playbooks, so a playbook `select` or
`content_ref` would have no licensed options to offer. With freeform
abilities, a Cutter player keeps Battleborn from the pack and types in their
playbook's other abilities from the book.

**Alternatives considered**:

- A playbook `select` with the seven names: the names and their meaning come
  from the core book, not the SRD, so it is a licence risk for little gain.
- Abilities as a plain `list`: the SRD abilities would have to be retyped
  every time.

### Engine numbers in the sheet, SRD text in the pack

**Choice**: The sheet holds the counts and labels: 12 actions, stress 9,
trauma 4, harm 2/2/1, armor 3, load 3/5/6, coin 4, stash 40, xp 6/6/6/8.
Only the ability descriptions go in the pack.

**Rationale**: Structure is not content (character sheet README,
"Licensing"). The numbers and labels make the sheet usable without the pack.
Prose that a player picks belongs in a catalog.

**Alternatives considered**:

- Trauma and vices as pack entries: they are fixed option lists with no prose
  a player needs at the table, and a `select` or `multiselect` is simpler.

### Attribute rating with `min(action, 1)`

**Choice**: Each attribute is computed as
`min(hunt,1) + min(study,1) + min(survey,1) + min(tinker,1)`, and the same for
the other two attributes.

**Rationale**: The SRD rates an attribute by how many of its actions have a
dot. The formula language has no boolean-to-number cast, but `min` with 1 on
a value from 0 to 4 does the same thing.

### Mule from the ability list

**Choice**: The load limit reads whether `abilities` holds the pack's Mule
entry. A freeform entry named Mule counts as well, through a `contains` check
on the list's names. A player-overridable `default_from` is the fallback, if
reading freeform names turns out not to be possible.

**Rationale**: Mule is the SRD's only rule that changes load, and players
expect the sheet to follow it.

### Setting names stop the converter instead of being dropped

**Choice**: A denylisted setting name in an ability's text is a hard error.

**Rationale**: The SRD is supposed to hold no Duskwall material at all, so a
hit means the SRD text changed or the parser went wrong. Either one needs a
person to look. Silently dropping the entry, as the PF2E converter does for
Reserved Material, would hide the problem.

**Alternatives considered**:

- Drop the entry and list it in the README: that suits a large book with
  known setting entries, not a small SRD that should have none.

### The pack follows the content-pack rules without a `requires` edge

**Choice**: The spec declares only `requires: [SPEC-0001]`, at the owner's
choice. The pack still follows the repository's content-pack conventions:
`_meta.json`, permanent ids, a committed converter and the README contents.
The spec restates the rules it relies on.

**Rationale**: It keeps the graph edges to what the owner chose, without
losing the rules.

## Architecture

```mermaid
flowchart LR
    subgraph upstream["Source (CC BY 3.0, SRD only)"]
        W["bladesinthedark.com SRD pages<br/>(wins on conflict)"]
        G["amazingrando/blades-in-the-dark-srd-content<br/>Blades-in-the-Dark-SRD.md"]
    end
    G -->|"local checkout path"| C["scripts/forged-in-the-dark/import_srd.py<br/>stdlib only · setting denylist"]
    W -.->|"manual check before publish"| C
    C --> P["content-packs/forged-in-the-dark-srd/<br/>_meta.json · ability.json"]
    P -->|"schema_id"| S["character-sheets/forged-in-the-dark/<br/>JSON · html/css · mobile html/css"]
    S --> E["engine block<br/>actions→attributes, stress, trauma,<br/>harm, armor, load, coin, stash, xp"]
    S --> I["Blades-only block<br/>vice types, generic xp triggers"]
    E -.->|"copied by"| WO["wicked-ones (later spec)"]
    S -.->|"crew data: later sheet"| CR["forged-in-the-dark-crew (later spec)"]
```

The engine block and the Blades-only block are kept apart in the JSON field
order and in the layout sections. `wicked-ones` then copies the engine block
and replaces the other one with its own (Dark Arts, the dungeon, minions).

## Risks / Trade-offs

- **The GitHub copy differs from the website.** → The converter reads the
  GitHub copy because it is reproducible. Before publishing, the output is
  checked by hand against the website, which wins on any difference, and the
  pack README records the commit.
- **The SRD markdown has `@TODO` gaps, or headings that change.** → If the
  converter cannot find its section, it fails loudly. The entry count is
  recorded in the README, so a drop is visible in review.
- **Players expect playbooks.** → The sheet and pack READMEs say plainly that
  the SRD has no playbooks, and that players type their book's abilities in
  as custom entries.
- **Engine fixes have to be copied to the later sheets by hand** (ADR-0004).
  → The engine block is kept separate, and later specs name this sheet as
  their source.

## Migration Plan

New sheet and new pack, so there is nothing to migrate. The rollback is to
remove both and rebuild the indexes.

## Open Questions

- Does the unread 40% of the SRD markdown hold crew-only text, more character
  abilities, or a copyright line to carry over? This must be checked before
  the converter's section boundaries are fixed.
- Does the SRD state the stress track length (9), the harm box counts and the
  xp track lengths directly? If not, the numbers come from the standard
  playbook structure, and the README should say so.
- Can a `contains` check over a `content_list`'s freeform names express
  "has Mule", or does the load limit fall back to an overridable default?
- Where does the healing clock's default of 4 segments come from (Vigorous
  makes it 3)? Confirm it in the SRD's healing section.

## Clarification Log

1. **Pack contents:** the SRD has no specific playbooks. → *A pack of the
   generic special abilities only. Trauma and vices are options on the sheet.
   Playbook details are free text.*
2. **Crew:** → *Later, as its own sheet.*
3. **Name:** the licence bans "Blades in the Dark" in a title. →
   *`forged-in-the-dark`, titled "Forged in the Dark".*
4. **Graph edges:** → *`implements: [ADR-0004]` and `requires: [SPEC-0001]`
   only.*
