# Forged in the Dark SRD Special Abilities

Content for the [`forged-in-the-dark`](../../character-sheets/forged-in-the-dark/) sheet,
from the Blades in the Dark System Reference Document (SRD):

| File | Entries | What it holds |
| --- | --- | --- |
| `ability.json` | 42 | The SRD's generic character special abilities, each with its rule and the SRD's explanation of it |

The SRD has no playbooks. Its special abilities are a list of examples for building
one, from Battleborn to Warded. Some share their names with abilities in the
core book's playbooks, but the text here is the SRD's own. Your playbook's other
abilities are not in the pack: add them on the sheet as custom abilities, typed
in from your book.

Mule has the id `mule`. The sheet's load limit reads that id, and also counts a
custom ability named Mule.

## Where it comes from

One Seven Design publishes the SRD on [bladesinthedark.com](https://bladesinthedark.com/),
and its text is also on GitHub as
[`amazingrando/blades-in-the-dark-srd-content`](https://github.com/amazingrando/blades-in-the-dark-srd-content),
which the licensing page links to. The pack was built from that repository at commit
`f141ed2c4ed8061b6833a57e37a314a03e4166ce` (2022-04-08):

```bash
git clone https://github.com/amazingrando/blades-in-the-dark-srd-content.git
cd blades-in-the-dark-srd-content && git checkout f141ed2c4ed8061b6833a57e37a314a03e4166ce
# then, from this repository
python3 scripts/forged-in-the-dark/import_srd.py /path/to/blades-in-the-dark-srd-content
python3 scripts/build_index.py
```

The converter, [`scripts/forged-in-the-dark/import_srd.py`](../../scripts/forged-in-the-dark/import_srd.py),
reads `Blades-in-the-Dark-SRD.md` and takes every heading between "Special
abilities" and "Character items" in the character playbook section as one
ability. It uses only Python's standard library and makes no network calls, and
two runs on one checkout write the same bytes. Each description is the ability's
rule, then the SRD's explanation of it (the grey text under the rule), as plain
paragraphs without the markdown's bold and italics. Ids are slugs of the names.

The crew special abilities (Deadly, Patron and the rest), crew upgrades and
everything else in the SRD are not in the pack. Crew material belongs to a later
crew sheet.

### Checked against the website

On 2026-12-13 every entry was compared with the
[character playbook page](https://bladesinthedark.com/character-playbook) on
bladesinthedark.com, which wins wherever the two differ. Apart from curly quotes,
they differed in four places, which the converter corrects as data in
`WEBSITE_FIXES`:

| Ability | Markdown | Website (used) |
| --- | --- | --- |
| Arcane fighter | "…vs. the supernatural.." | "…vs. the supernatural." |
| Supernatural Ward | "Supernatural ward" | "Supernatural Ward" |
| The Devil's Footsteps | "The devil's footsteps" | "The Devil's Footsteps" |
| Iron Will | "Iron will" | "Iron Will" |

The other names keep the SRD's sentence case ("Not to be trifled with"), as the
website does.

## No setting material

The SRD leaves out the Duskwall setting, its NPCs, artwork and maps, and the
rest of the core book. The converter holds a denylist of the setting's names, and
stops with an error naming the ability and the term if any ability contains one,
rather than dropping it:

- Duskwall and Doskvol
- the Shattered Isles
- Akoros, Skovlan, Iruvia, Severos, Tycheros and the Dagger Isles

None of the 42 abilities names any of them.

## Licence

This work is based on Blades in the Dark (found at http://www.bladesinthedark.com/), product of One Seven Design, developed and authored by John Harper, and licensed for our use under the Creative Commons Attribution 3.0 Unported license (http://creativecommons.org/licenses/by/3.0/).

That wording was copied on 2026-12-13 from One Seven Design's
[licensing page](https://bladesinthedark.com/node/33), which requires it. The
licence covers the SRD only, and this pack does not use the Blades in the Dark
name in its title. One Seven Design does not endorse this pack.
