# Design: Starfinder 2E Note Templates

## Context

[ADR-0003](../../../adrs/ADR-0003-starfinder-2e-note-templates.md) decided to ship hand-written structure, not pre-filled rules text. This design records how the eight templates are laid out and why.

## Layout

```
templates/starfinder-2e/
├── _folder.yml                      # name: Starfinder 2e
├── sf2e-starship-scene/             # priority 1
├── sf2e-victory-point-subsystem/    # priority 1
├── sf2e-encounter/                  # priority 1
├── sf2e-hazard/                     # priority 1
├── sf2e-star-system/                # priority 2
├── sf2e-station/                    # priority 2
├── sf2e-item/                       # priority 2
└── sf2e-creature/                   # priority 2
```

Each directory holds `<id>.yml` and `<id>.md`. The folder is for people reading the repository: Grimoire groups the browser by the manifest's `system` and `category`.

## Decisions

- **One category per template, from the existing list.** The format guide asks authors not to add a category per template. Starship Scene, Victory Point Subsystem, Encounter and Hazard all go under Encounters.
- **Encounters carry the subsystems.** The Draw Steel montage test and negotiation templates sit under Encounters too, so a Victory Point Subsystem does the same.
- **`visibility: gm` everywhere.** These are prep pages. A GM who wants a player-facing copy changes the setting.
- **Blank, not lorem ipsum.** An empty cell reads as "fill me in".
- **Starship Scene takes its player-ship field names from the starship sheet**, so a GM moving between the sheet and the page sees the same words.
- **No numbers.** DCs, threat budgets and XP come from the book. The templates give them a place to go.

## Risks

- **Field names drift from the books.** The owner's review is the only check. A field named wrongly is a text edit and a version bump.
- **The Starship Scene is the least certain template.** Starship scenes have their own structure in the books, and the template's phases and crew-role tables are deliberately generic until the owner has checked them against GM Core.
