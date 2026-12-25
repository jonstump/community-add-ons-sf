#!/usr/bin/env python3
"""Write the reference panels of the Starfinder 2E GM screen preset.

    python3 scripts/foundry-pf2e/gm_screen.py /path/to/pf2e [--preset PATH]

The eleven reference panels of `gm-screens/starfinder-2e/starfinder-2e.json`
are **generated** from Foundry VTT's Starfinder GM Screen journal: the two
`Conditions…` panels, and the nine panels named in `PANELS` below. This script
sets their `config.sections` (and the conditions panels' `title`) and nothing
else, so the board layout, the party and initiative panels and the scratch
note stay hand-written. Do not hand-edit the generated panels; change Foundry
or this script and run it again, then run `scripts/build_index.py`.

`--preset` names the preset to rewrite and defaults to the one above; it
exists so a run can target a scratch copy or a test fixture.

The data is read from this commit of https://github.com/foundryvtt/pf2e:

    git clone --filter=blob:none --sparse https://github.com/foundryvtt/pf2e.git
    cd pf2e
    git checkout 6b1bc5fd06080261a9ace4ab31307a9173a65f33
    git sparse-checkout set packs/sf2e/journals static/lang

The journal records no licence for its pages, so only the pages in `PAGES`
are taken. Each names the book its text comes from, as the repository owner
checked it against the books; only ORC books may be named. Every other page
is reported as skipped, and a listed page missing from the journal is an
error. Both the `sf2e` and the `pf2e` Reserved Material denylists apply.

Text cleaning and the denylists come from `import_pf2e.py` next door, so a
fix to its `text()` reaches the packs and the preset together. Standard
library only.
"""
# Governing: ADR-0002 (journal pages through a checked page list), SPEC-0006
from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import import_pf2e

# Both games' denylists, read once; every scrub() goes through this.
# Governing: SPEC-0006 REQ "Pages From the GM Screen Journal" (both denylists)
RESERVED = import_pf2e.Reserved(["pf2e", "sf2e"])

ROOT = pathlib.Path(__file__).resolve().parents[2]
PRESET = ROOT / "gm-screens" / "starfinder-2e" / "starfinder-2e.json"
JOURNAL = pathlib.Path("packs") / "sf2e" / "journals" / "gm-screen.json"

# Grimoire's limits on a reference panel (schema/gm-screen.schema.json):
# 30 sections, 8,000 characters of text in one, 60,000 in the panel.
MAX_SECTIONS = 30
MAX_SECTION_TEXT = 8_000
MAX_PANEL_TEXT = 60_000
PAGE_HEADING = "##"  # Grimoire draws `##` larger than the journal's `####` sub-headings

PLAYER_CORE = "Starfinder Player Core"
GM_CORE = "Starfinder GM Core"
ALIEN_CORE = "Starfinder Alien Core"

#: The conditions page, written as the two `Conditions X–Y` panels.
CONDITIONS = "Conditions"

#: The other owned panels, in the page list's order: untabbed panels hold one section
#: joining their pages, tabbed panels one section per page.
# Governing: SPEC-0006 REQ "Reference Panels"
PANELS = {
    "Checks and DCs": False,
    "Dying and Recovery": False,
    "Building Encounters": False,
    "Combat": True,
    "Senses and Exploration": True,
    "Skills and Downtime": True,
    "Starfinder": True,
    "Subsystems": True,
}

#: The page list: journal page name, its book, and its panel, in section order.
#: Each book was checked by the repository owner against the published book
#: (PR #41); SPEC-0006 holds the same list with page numbers.
# Governing: SPEC-0006 REQ "Pages From the GM Screen Journal"
PAGES = [
    (CONDITIONS, PLAYER_CORE, CONDITIONS),
    ("Simple DCs", GM_CORE, "Checks and DCs"),
    ("DCs by Level", GM_CORE, "Checks and DCs"),
    ("DC Adjustments", GM_CORE, "Checks and DCs"),
    ("Creature Identification", GM_CORE, "Checks and DCs"),
    ("Death, Dying and Unconscious", PLAYER_CORE, "Dying and Recovery"),
    ("Hero Points", PLAYER_CORE, "Dying and Recovery"),
    ("Treat Wounds", PLAYER_CORE, "Dying and Recovery"),
    ("XP Awards", GM_CORE, "Building Encounters"),
    ("Encounter Budget", GM_CORE, "Building Encounters"),
    ("Monster Adjustments", ALIEN_CORE, "Building Encounters"),
    ("Basic Actions", PLAYER_CORE, "Combat"),
    ("Bonuses and Penalties", PLAYER_CORE, "Combat"),
    ("Terrain and Cover", PLAYER_CORE, "Combat"),
    ("Size and Reach", PLAYER_CORE, "Combat"),
    ("Falling", PLAYER_CORE, "Combat"),
    ("Counteracting", PLAYER_CORE, "Combat"),
    ("Special Battles", PLAYER_CORE, "Combat"),
    ("Summon Trait", PLAYER_CORE, "Combat"),
    ("Traits", PLAYER_CORE, "Combat"),
    ("Light", PLAYER_CORE, "Senses and Exploration"),
    ("Senses", PLAYER_CORE, "Senses and Exploration"),
    ("Detecting Creatures", PLAYER_CORE, "Senses and Exploration"),
    ("Detecting and Stealth with Other Senses", PLAYER_CORE, "Senses and Exploration"),
    ("Exploration Activities", PLAYER_CORE, "Senses and Exploration"),
    ("Travel Speed", PLAYER_CORE, "Senses and Exploration"),
    ("Resting", PLAYER_CORE, "Senses and Exploration"),
    ("Weather Effects", GM_CORE, "Senses and Exploration"),
    ("Environmental Damage", GM_CORE, "Senses and Exploration"),
    ("Structures and Force Open DCs", GM_CORE, "Senses and Exploration"),
    ("Skill Actions", PLAYER_CORE, "Skills and Downtime"),
    ("Bulk and Encumbered", PLAYER_CORE, "Skills and Downtime"),
    ("Earn Income Tasks", PLAYER_CORE, "Skills and Downtime"),
    ("Downtime Events", GM_CORE, "Skills and Downtime"),
    ("Cost of Living", GM_CORE, "Skills and Downtime"),
    ("Treasure", GM_CORE, "Skills and Downtime"),
    ("Improving Equipment", PLAYER_CORE, "Skills and Downtime"),
    ("Hacking", GM_CORE, "Starfinder"),
    ("Cinematic Starship Scenes", GM_CORE, "Starfinder"),
    ("Victory Points", GM_CORE, "Subsystems"),
    ("Influence", GM_CORE, "Subsystems"),
    ("Attitudes", PLAYER_CORE, "Subsystems"),
    ("Research", GM_CORE, "Subsystems"),
    ("Chases", GM_CORE, "Subsystems"),
    ("Infiltration", GM_CORE, "Subsystems"),
]

_LOCALIZE = re.compile(r"@Localize\[([^\]]+)\](?:\{([^}]*)\})?")
_EMBED = re.compile(r"@Embed\[[^\]]*\](?:\{([^}]*)\})?")
_TABLE = re.compile(r"<table\b[^>]*>(.*?)</table>", re.S | re.I)
_ROW = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S | re.I)
_CELL = re.compile(r"<(td|th)\b([^>]*)>(.*?)</\1>", re.S | re.I)
_CAPTION = re.compile(r"<caption\b[^>]*>(.*?)</caption>", re.S | re.I)
_SPAN_ATTR = re.compile(r'\b(colspan|rowspan)\s*=\s*"?(\d+)"?', re.I)
#: The journal ends each page with its section and its source, the source
#: floated right: kept as one `Source:` line so a GM knows where to read on.
_FOOTER = re.compile(r'<p>\s*<em>\s*Section:[^<]*</em>\s*<span style="float:\s*right">'
                     r'\s*<em>([^<]*)</em>\s*</span>\s*</p>', re.I)
_HEADING = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1>", re.S | re.I)
_ICON = re.compile(r'<span class="pf2-icon">([^<]*)</span>', re.I)
_SUP = re.compile(r"<sup\b[^>]*>(.*?)</sup>", re.S | re.I)
_STRONG = re.compile(r"<(strong|b)\b[^>]*>(.*?)</\1>", re.S | re.I)
_MARK = "\u0000"  # stands in for a Markdown table's lines while text() runs


def read_json(path: pathlib.Path):
    """One Foundry or preset file, or a one-line error naming it."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        # Governing: SPEC-0006 REQ "Error Handling Standards"
        import_pf2e.fail(f"error: {path}: {error}")


# --- inputs ----------------------------------------------------------------------


def check_source(source: pathlib.Path) -> tuple[dict, dict, dict]:
    """The journal's pages by name and both language files, or an error."""
    # Governing: SPEC-0006 REQ "Error Handling Standards"
    path = source / JOURNAL
    if not path.is_file():
        import_pf2e.fail(f"error: {path}: not found "
                         "(sparse-checkout packs/sf2e/journals?)")
    journal = read_json(path)
    pages = journal.get("pages") if isinstance(journal, dict) else None
    if not isinstance(pages, list):
        import_pf2e.fail(f"error: {path}: no pages list")
    by_name: dict[str, str] = {}
    for index, page in enumerate(pages):
        name = page.get("name") if isinstance(page, dict) else None
        if not isinstance(name, str) or not name:
            import_pf2e.fail(f"error: {path}: page {index + 1} has no name")
        content = (page.get("text") or {}).get("content") if isinstance(page.get("text"), dict) else None
        by_name[name] = content if isinstance(content, str) else ""
    languages = {}
    for name in ("en", "sf2e-overrides-en"):
        lang = source / "static" / "lang" / f"{name}.json"
        if not lang.is_file():
            import_pf2e.fail(f"error: {lang}: not found "
                             "(sparse-checkout static/lang?)")
        languages[name] = read_json(lang)
    return by_name, languages["en"], languages["sf2e-overrides-en"]


def owned_titles() -> list[str]:
    return list(PANELS)


def read_preset(path: pathlib.Path) -> tuple[dict, list[int], dict[str, int]]:
    """The preset, its two Conditions panels' indices, and the others' by title.

    The generator owns a panel by its title, so hand-moved panels and edited
    stats survive a run. Each owned panel must be there exactly once (the
    conditions panels twice), so a hand-renamed or deleted one is an error
    rather than a silent surprise.
    """
    # Governing: SPEC-0006 REQ "Generator"
    preset = read_json(path)
    panels = preset.get("panels") if isinstance(preset, dict) else None
    if not isinstance(panels, list):
        import_pf2e.fail(f"error: {path}: no panels list")
    for index, panel in enumerate(panels):
        if not isinstance(panel, dict):
            # Governing: SPEC-0006 REQ "Error Handling Standards"
            import_pf2e.fail(f"error: {path}: panel {index + 1} is not an object")
    references = [(index, str(panel.get("title", ""))) for index, panel in enumerate(panels)
                  if panel.get("kind") == "reference"]
    conditions = [index for index, title in references if title.startswith(CONDITIONS)]
    if len(conditions) != 2:
        import_pf2e.fail(f"error: {path}: found {len(conditions)} Conditions "
                         "panels, need exactly 2")
    others: dict[str, int] = {}
    for title in owned_titles():
        found = [index for index, panel_title in references if panel_title == title]
        if len(found) != 1:
            import_pf2e.fail(f'error: {path}: found {len(found)} reference panels '
                             f'titled "{title}", need exactly 1')
        others[title] = found[0]
    return preset, conditions, others


def check_pages(by_name: dict[str, str]) -> list[str]:
    """The journal pages not in the list, after checking every listed one is there."""
    # Governing: SPEC-0006 REQ "Pages From the GM Screen Journal"
    for name, _book, panel in PAGES:
        if name not in by_name:
            import_pf2e.fail(f'error: "{name}": listed page is not in the journal')
        if panel != CONDITIONS and panel not in PANELS:
            import_pf2e.fail(f'error: "{name}": listed for unknown panel "{panel}"')
    listed = {name for name, _book, _panel in PAGES}
    return [name for name in by_name if name not in listed]


# --- text --------------------------------------------------------------------------


def localize(value: str, page: str, en: dict, overrides: dict) -> str:
    """`@Localize[key]` replaced by the key's text, Starfinder's first.

    A label in braces after the macro wins, as elsewhere in the converter;
    otherwise the overrides file is read first, so Sickened says serums.
    """
    # Governing: SPEC-0006 REQ "Page Text" (step 1)
    def replace(match: re.Match) -> str:
        if match.group(2):
            return match.group(2)
        key = match.group(1)
        for table in (overrides, en):
            node = table
            for part in key.split("."):
                node = node.get(part) if isinstance(node, dict) else None
                if node is None:
                    break
            if isinstance(node, str):
                return node
        import_pf2e.fail(f'error: "{page}": @Localize[{key}] is in neither '
                         "language file")

    return _LOCALIZE.sub(replace, value)


def inline(markup: str) -> str:
    """One table cell or heading as a single line of plain text."""
    value = import_pf2e.text(markup)
    value = re.sub(r"\n+- ", " • ", "\n" + value).strip(" •\n")
    # Paragraphs in one cell (a list of actions, say) are kept apart by "; "
    # unless the first already ends a sentence.
    joined = ""
    for paragraph in value.split("\n\n"):
        paragraph = re.sub(r"\s*\n\s*", " ", paragraph).strip()
        if not paragraph:
            continue
        if joined:
            joined += " " if joined.endswith((".", "!", "?", ":")) else "; "
        joined += paragraph
    return joined


def prepare(markup: str) -> str:
    """The journal's own markup turned into what `text()` and Markdown can carry."""
    # Governing: SPEC-0006 REQ "Page Text"
    # A label after @Embed stands for it; without one the embedded action is
    # dropped, and the heading above it still names it.
    markup = _EMBED.sub(lambda match: match.group(1) or "", markup)
    markup = _FOOTER.sub(lambda match: f"<p>*Source: {inline(match.group(1))}*</p>", markup)
    markup = _ICON.sub(lambda match: f'<span class="action-glyph">{match.group(1)}</span>', markup)
    markup = _SUP.sub(lambda match: f" ({inline(match.group(1))})", markup)
    markup = _STRONG.sub(lambda match: f"**{match.group(2).strip()}**"
                         if match.group(2).strip() else "", markup)
    return markup


def cells(row: str) -> list[tuple[str, int, int, bool]]:
    """A row's cells: text, colspan, rowspan, and whether it is a header cell."""
    result = []
    for kind, attributes, body in _CELL.findall(row):
        spans = {name.lower(): int(value) for name, value in _SPAN_ATTR.findall(attributes)}
        value = inline(body.replace("**", "")) if kind.lower() == "th" else inline(body)
        result.append((value.replace("|", "\\|"), max(spans.get("colspan", 1), 1),
                       max(spans.get("rowspan", 1), 1), kind.lower() == "th"))
    return result


def grid(table: str) -> tuple[list[list[str]], list[bool], list[str]]:
    """The table's rows as a rectangular grid, which rows are all header cells,
    and the notes: rows whose one cell spans the whole table."""
    rows = [cells(row) for row in _ROW.findall(table)]
    rows = [row for row in rows if row]
    width = max((sum(span for _value, span, _rows, _th in row) for row in rows), default=0)
    result: list[list[str]] = []
    headers: list[bool] = []
    notes: list[str] = []
    pending: dict[int, tuple[str, int]] = {}  # column -> (text, rows still to fill)
    for row in rows:
        if width > 1 and len(row) == 1 and row[0][1] >= width:
            notes.append(row[0][0])
            continue
        line: list[str] = []
        queue = list(row)
        column = 0
        while queue or column in pending:
            if column in pending:
                value, left = pending.pop(column)
                line.append(value)
                if left > 1:
                    pending[column] = (value, left - 1)
                column += 1
                continue
            value, span, down, _th = queue.pop(0)
            for _ in range(span):
                if down > 1:
                    pending[column] = (value, down - 1)
                line.append(value)
                column += 1
        result.append(line)
        headers.append(all(th for _value, _span, _down, th in row))
    width = max([width] + [len(line) for line in result])
    result = [line + [""] * (width - len(line)) for line in result]
    return result, headers, notes


def markdown_table(match: re.Match) -> str:
    """One HTML table as a GFM table, or as paragraphs when it has one column."""
    # Governing: SPEC-0006 REQ "Page Text" (step 3)
    table = match.group(1)
    caption = _CAPTION.search(table)
    table = _CAPTION.sub("", table)
    rows, headers, notes = grid(table)
    parts: list[str] = []
    if caption and inline(caption.group(1)):
        parts.append(f"<p>**{inline(caption.group(1)).strip('*')}**</p>")
    if rows and len(rows[0]) == 1:
        # A one-column table is boxed prose, not a table: its cells become paragraphs.
        parts.extend(f"<p>{value}</p>" for value in (line[0] for line in rows) if value)
    elif rows:
        if headers[0]:
            head, body = rows[0], rows[1:]
        else:
            head, body = [""] * len(rows[0]), rows
        lines = ["| " + " | ".join(head) + " |",
                 "|" + "|".join(" --- " for _ in head) + "|"]
        lines += ["| " + " | ".join(line) + " |" for line in body]
        parts.append("<p>" + _MARK.join(html.escape(line, quote=False)
                                                for line in lines) + "</p>")
    parts.extend(f"<p>{note}</p>" for note in notes if note)
    return "".join(parts)


_FIRST_CELL = re.compile(r"(?m)^(\| )((?:[^|\\\n]|\\.)+?)( \|)")
MAX_UNBROKEN = 40  # a first cell longer than this may still wrap
NBSP = " "
WORD_JOINER = "⁠"


def unbroken_first_column(text: str) -> str:
    """Every Markdown table's first cells kept on one line.

    Grimoire sizes a table's columns to fit, so a long rules column squeezes
    the name column down to its longest word. A non-breaking space between the
    words, and a word joiner after each hyphen, make the browser give the
    column the whole name.
    """
    # Governing: SPEC-0006 REQ "Page Text" (first column on one line)
    def keep(match: re.Match) -> str:
        cell = match.group(2)
        if len(cell) > MAX_UNBROKEN or set(cell) <= {"-", " "}:
            return match.group(0)
        cell = cell.replace(" ", NBSP).replace("-", "-" + WORD_JOINER)
        return match.group(1) + cell + match.group(3)
    return _FIRST_CELL.sub(keep, text)


def headings(markup: str) -> str:
    """Journal headings as `####` Markdown headings, under the page's `###`."""
    return _HEADING.sub(lambda match: f"<p>#### {inline(match.group(2).replace('**', ''))}</p>"
                        if inline(match.group(2)) else "", markup)


#: A citation line: "*Source: Starfinder GM Core pg. 53*", or the bare
#: "Starfinder Player Core pg. 370" a few pages use.
_CITATION = re.compile(r"(?m)^\\?\*?(?:Source: )?Starfinder [A-Z][A-Za-z ]+(?: pg\. [0-9][0-9, and-]*)?\*?$")


def scrub(body: str) -> str:
    """`body` without the setting, as the converter scrubs a pack entry.

    A sentence whose rule cannot be kept without the setting stops the run, so a
    person decides, rather than a panel shipping without its rule.
    """
    # A page's "*Source: Starfinder Player Core pg. N*" line is a citation the
    # preset keeps, not rules text. It names the game, which is reserved, so it
    # is set aside while the rest is scrubbed and put back after.
    cites: list[str] = []

    def hold(match: re.Match) -> str:
        cites.append(match.group(0))
        return f"CITATION{len(cites) - 1}MARK"

    body = _CITATION.sub(hold, body)
    try:
        body = RESERVED.scrub(body)
    except import_pf2e.RuleLost as lost:
        import_pf2e.fail(f"error: setting term in a rule sentence: {lost}")
    return re.sub(r"CITATION(\d+)MARK", lambda m: cites[int(m.group(1))], body)


def page_text(name: str, markup: str, en: dict, overrides: dict) -> str:
    """A listed page's text: no HTML tag, no `@` macro, tables in Markdown."""
    # Governing: SPEC-0006 REQ "Page Text"
    markup = localize(markup, name, en, overrides)
    markup = prepare(markup)
    markup = headings(markup)
    markup = _TABLE.sub(markdown_table, markup)
    body = import_pf2e.text(markup).replace(_MARK, "\n")
    body = re.sub(r"\*\*\s*\*\*", "", body)
    # A footnote line opening with "* " would read as a Markdown bullet.
    body = re.sub(r"(?m)^\* ", r"\\* ", body)
    body = unbroken_first_column(scrub(body))
    if not body.strip():
        import_pf2e.fail(f'error: "{name}": no text after cleaning')
    return body.strip()


_OWN_RULES = re.compile(r"(@UUID\[Compendium\.sf2e\.conditions\.Item\.([^\]]+)\]</td>\s*<td>\s*(?:<p>)?\s*)"
                        r"@Localize\[PF2E\.condition\.(\w+)\.rules\]")


def own_rules(match: re.Match, en: dict, overrides: dict) -> str:
    """A row whose rules cell points at another condition's rules gets its own.

    At the pinned commit the journal gives Dazzled the rules of concealed; the
    row is corrected to Dazzled's own rules, and the run says so.
    """
    # Governing: SPEC-0006 REQ "Conditions Summary Panels" (each row its own rules)
    prefix, name, key = match.group(1), match.group(2), match.group(3)
    slug = re.sub(r"[^a-z]", "", name.lower())
    if slug == key.lower():
        return match.group(0)
    for table in (overrides, en):
        known = (table.get("PF2E") or {}).get("condition") or {}
        own = next((k for k in known if k.lower() == slug), None)
        rules = known.get(own) or {} if own else {}
        if isinstance(rules, dict) and isinstance(rules.get("rules"), str):
            CORRECTED.append(f"{name}: the journal gives the rules of {key}; "
                             f"using {name}'s own")
            return f"{prefix}@Localize[PF2E.condition.{own}.rules]"
    return match.group(0)


#: Rows `own_rules()` corrected, for the run's report.
CORRECTED: list[str] = []


def condition_rows(markup: str, en: dict, overrides: dict) -> list[tuple[str, str]]:
    """The Conditions page's table as (name, rules) rows, in the journal's order."""
    # Governing: SPEC-0006 REQ "Conditions Summary Panels"
    markup = _OWN_RULES.sub(lambda match: own_rules(match, en, overrides), markup)
    markup = localize(markup, CONDITIONS, en, overrides)
    table = _TABLE.search(markup)
    if not table:
        import_pf2e.fail(f'error: "{CONDITIONS}": no table on the page')
    rows = []
    for row in _ROW.findall(table.group(1)):
        found = [body for _kind, _attributes, body in _CELL.findall(row)]
        if not found:
            continue
        if len(found) != 2:
            import_pf2e.fail(f'error: "{CONDITIONS}": a row has {len(found)} cells, need 2')
        name, rules = (inline(prepare(cell)).replace("|", "\\|") for cell in found)
        if not name or not rules:
            import_pf2e.fail(f'error: "{CONDITIONS}": a row has an empty cell')
        rows.append((name, rules))
    return rows


# --- panels --------------------------------------------------------------------------


def blocks(body: str) -> list[str]:
    """A page's text cut at its `####` headings, the lead before the first kept whole."""
    parts = re.split(r"\n\n(?=#### )", body)
    return [part.strip() for part in parts if part.strip()]


def table_chunks(table: str, limit: int = MAX_SECTION_TEXT) -> list[str]:
    """A Markdown table too long for one section, cut between rows.

    Every chunk repeats the header and separator rows, so each reads as a
    table on its own.
    """
    lines = table.split("\n")
    head, rows = lines[:2], lines[2:]
    chunks: list[list[str]] = []
    for row in rows:
        if chunks and len("\n".join(head + chunks[-1] + [row])) <= limit:
            chunks[-1].append(row)
        else:
            chunks.append([row])
    return ["\n".join(head + chunk) for chunk in chunks]


def units(name: str, block: str, limit: int = MAX_SECTION_TEXT) -> list[str]:
    """A heading block too long for one section, as pieces that each fit.

    It is cut between paragraphs, and a table between rows; a single
    paragraph over the limit stops the run.
    """
    result: list[str] = []
    for paragraph in block.split("\n\n"):
        if len(paragraph) <= limit:
            result.append(paragraph)
        elif paragraph.startswith("| ") and "\n| --- " in paragraph:
            result.extend(table_chunks(paragraph, limit))
        else:
            # Governing: SPEC-0006 REQ "Error Handling Standards"
            import_pf2e.fail(f'error: "{name}": a paragraph of {len(paragraph)} '
                             f"characters is over the {limit}-character limit")
    return result


def page_heading(title: str) -> str:
    """The heading a page or tab section opens with, and the blank line after it."""
    return f"{PAGE_HEADING} {title}\n\n"


def split_long(name: str, body: str) -> list[dict]:
    """One section for the page, or `<page> (1)`, `(2)`… cut at its headings.

    Whole heading blocks fill each section; a block too long for one section
    is cut between its paragraphs, and a table between its rows.
    """
    # Governing: SPEC-0006 REQ "Reference Panels" (a page longer than 8,000 characters)
    # Room is kept for the section's own heading, which panel_sections() adds.
    limit = MAX_SECTION_TEXT - len(page_heading(f"{name} (99)"))
    if len(body) <= limit:
        return [{"title": name, "text": body}]
    pieces: list[str] = []
    for block in blocks(body):
        if len(block) > limit:
            for unit in units(name, block, limit):
                if pieces and len(pieces[-1]) + 2 + len(unit) <= limit:
                    pieces[-1] += "\n\n" + unit
                else:
                    pieces.append(unit)
            continue
        if pieces and len(pieces[-1]) + 2 + len(block) <= limit:
            pieces[-1] += "\n\n" + block
        else:
            pieces.append(block)
    return [{"title": f"{name} ({number})", "text": piece}
            for number, piece in enumerate(pieces, start=1)]


def conditions_halves(rows: list[tuple[str, str]]) -> list[dict]:
    """The two conditions panels' one section each: title and Markdown table."""
    # Governing: SPEC-0006 REQ "Conditions Summary Panels"
    cut = (len(rows) + 1) // 2
    halves = []
    for half in (rows[:cut], rows[cut:]):
        if not half:
            import_pf2e.fail(f'error: "{CONDITIONS}": too few rows to split in two')
        title = f"{CONDITIONS} {half[0][0][0]}–{half[-1][0][0]}"
        lines = ["| Condition | Rules |", "| --- | --- |"]
        lines += [f"| {name} | {rules} |" for name, rules in half]
        text = unbroken_first_column(scrub("\n".join(lines)))
        if len(text) > MAX_SECTION_TEXT:
            import_pf2e.fail(f"error: {title}: {len(text)} characters, over the "
                             f"{MAX_SECTION_TEXT}-character limit")
        # The section is untitled: Grimoire would repeat the panel's title above it.
        halves.append({"title": title, "sections": [{"title": "", "text": text}]})
    return halves


def panel_sections(texts: dict[str, str]) -> dict[str, list[dict]]:
    """Every other owned panel's sections, in the page list's order."""
    # Governing: SPEC-0006 REQ "Reference Panels"
    result: dict[str, list[dict]] = {title: [] for title in PANELS}
    for name, _book, panel in PAGES:
        if panel == CONDITIONS:
            continue
        if PANELS[panel]:
            # Grimoire shows a tab's title only on its button, so the text names it too.
            result[panel].extend({"title": section["title"],
                                  "text": page_heading(section["title"]) + section["text"]}
                                 for section in split_long(name, texts[name]))
        else:
            result[panel].append({"title": name, "text": page_heading(name) + texts[name]})
    for panel, tabbed in PANELS.items():
        sections = result[panel]
        if not tabbed:
            joined = "\n\n".join(section["text"] for section in sections)
            if len(joined) > MAX_SECTION_TEXT:
                import_pf2e.fail(f"error: {panel}: {len(joined)} characters in its one "
                                 f"section, over the {MAX_SECTION_TEXT}-character limit")
            # Untitled: Grimoire would repeat the panel's title above a lone section.
            sections = result[panel] = [{"title": "", "text": joined}]
        check_panel(panel, sections)
    return result


def check_panel(title: str, sections: list[dict]) -> None:
    # Governing: SPEC-0006 REQ "Reference Panels" (panel limits)
    if len(sections) > MAX_SECTIONS:
        import_pf2e.fail(f"error: {title}: {len(sections)} sections, over the "
                         f"limit of {MAX_SECTIONS}")
    size = sum(len(section["text"]) for section in sections)
    if size > MAX_PANEL_TEXT:
        import_pf2e.fail(f"error: {title}: sections hold {size} characters, "
                         f"over the panel limit of {MAX_PANEL_TEXT}")
    for section in sections:
        if len(section["text"]) > MAX_SECTION_TEXT:
            import_pf2e.fail(f'error: {title}: section "{section["title"]}" is '
                             f'{len(section["text"])} characters, over the '
                             f"{MAX_SECTION_TEXT}-character limit")


def with_ids(sections: list[dict], panel: str) -> list[dict]:
    """Each section with an `id` made from its title, placed first.

    Grimoire keeps a section's id only when it is a plain token of at most 40
    characters, and makes one up otherwise; a slug of the title is stable from
    run to run, so the board Grimoire loads is the file as written. An untitled
    section takes its panel's title instead.
    """
    # Governing: SPEC-0006 REQ "Reference Panels" (section ids)
    result = []
    for section in sections:
        token = import_pf2e.slug(section["title"] or panel)[:40].strip("-") or "section"
        result.append({"id": token, "title": section["title"], "text": section["text"]})
    return result


def write(preset: dict, conditions: list[int], halves: list[dict], others: dict[str, int],
          sections: dict[str, list[dict]], path: pathlib.Path) -> None:
    """Set the owned panels' sections (and the conditions panels' titles), once."""
    # Governing: SPEC-0006 REQ "Generator"
    for index, half in zip(conditions, halves):
        panel = preset["panels"][index]
        panel["title"] = half["title"]
        panel.setdefault("config", {})["sections"] = with_ids(half["sections"], half["title"])
    for title, index in others.items():
        preset["panels"][index].setdefault("config", {})["sections"] = with_ids(sections[title],
                                                                                 title)
    path.write_text(json.dumps(preset, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


# --- the run ---------------------------------------------------------------------------


def run(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(
        description="Generate the Starfinder 2E GM screen's reference panels "
                    "from a sparse checkout of foundryvtt/pf2e.")
    parser.add_argument("source", help="path to that checkout")
    parser.add_argument("--preset", type=pathlib.Path, default=PRESET,
                        help="preset to rewrite (default: %(default)s)")
    args = parser.parse_args(argv)


    # Every check runs before anything is written, so a failing run leaves the
    # preset exactly as it found it.
    # Governing: SPEC-0006 REQ "Error Handling Standards"
    by_name, en, overrides = check_source(pathlib.Path(args.source))
    preset, conditions, others = read_preset(args.preset)
    skipped = check_pages(by_name)

    halves = conditions_halves(condition_rows(by_name[CONDITIONS], en, overrides))
    texts = {name: page_text(name, by_name[name], en, overrides)
             for name, _book, panel in PAGES if panel != CONDITIONS}
    sections = panel_sections(texts)

    write(preset, conditions, halves, others, sections, args.preset)

    for half in halves:
        rows = half["sections"][0]["text"].count("\n") - 1
        print(f"{half['title']}: 1 section, {rows} rows")
    for title in PANELS:
        print(f"{title}: {len(sections[title])} sections")
    for note in CORRECTED:
        print(f"corrected: {note}")
    for name in skipped:
        print(f"skipped: {name} (not in the page list)")


if __name__ == "__main__":
    run(sys.argv[1:])
