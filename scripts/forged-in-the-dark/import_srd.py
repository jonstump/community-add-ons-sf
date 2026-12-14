#!/usr/bin/env python3
"""Build the forged-in-the-dark-srd content pack from the Blades in the Dark SRD.

    git clone https://github.com/amazingrando/blades-in-the-dark-srd-content.git
    # then, from this repository
    python3 scripts/forged-in-the-dark/import_srd.py /path/to/blades-in-the-dark-srd-content

One Seven Design publishes the SRD under CC BY 3.0. Its character playbook
section ends with about forty generic special abilities, and those are the
whole pack: the crew special abilities, crew upgrades and everything else stay
out. The converter reads `Blades-in-the-Dark-SRD.md` from a local checkout,
takes every heading between "## Special abilities" and "## Character items" as
one ability, and writes `ability.json` in the SRD's order. It makes no network
calls and uses only the standard library, so two runs on one checkout write the
same bytes.

Each ability's description is its rule, then the SRD's explanation of it (the
quoted paragraphs under the rule), as plain text without the markdown emphasis.
Where the markdown and bladesinthedark.com differ, the website wins: those
corrections are data in `WEBSITE_FIXES` below.

The SRD should hold no setting material at all. A name from `SETTING_NAMES` in
any ability is a hard error naming the ability and the term, because it means
the SRD text changed or the parser went wrong, and a person has to look.

Every failure exits non-zero with one line naming the problem, before any file
is written.
"""
# Governing: SPEC-0008 REQ "SRD Abilities Pack", REQ "Setting Material Excluded",
# REQ "Committed, Reproducible Converter", REQ "Error Handling Standards", ADR-0004
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRD_FILE = "Blades-in-the-Dark-SRD.md"
SECTION_START = "## Special abilities"
SECTION_END = "## Character items"
DEFAULT_OUT = REPO / "content-packs" / "forged-in-the-dark-srd"

# Duskwall's names, which the SRD leaves out. A hit stops the run.
SETTING_NAMES = (
    "Duskwall",
    "Doskvol",
    "Shattered Isles",
    "Akoros",
    "Skovlan",
    "Iruvia",
    "Severos",
    "Tycheros",
    "Dagger Isles",
)

# Where bladesinthedark.com reads differently from the markdown, the website
# wins. Keyed by the markdown's heading; each value replaces the name, or maps
# a phrase in the description to the website's.
WEBSITE_FIXES: dict[str, dict] = {
    "Arcane fighter": {"text": {"vs. the supernatural..": "vs. the supernatural."}},
    "Supernatural ward": {"name": "Supernatural Ward"},
    "The devil's footsteps": {"name": "The Devil's Footsteps"},
    "Iron will": {"name": "Iron Will"},
}

HEADING = re.compile(r"^(#{2,3}) (.+?)\s*$")


class ConvertError(Exception):
    """One line naming what went wrong; the run writes nothing."""


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def plain(text: str) -> str:
    """Markdown emphasis off, spaces collapsed."""
    text = text.replace("**", "").replace("*", "")
    return re.sub(r"\s+", " ", text).strip()


def paragraphs(lines: list[str]) -> tuple[list[str], list[str]]:
    """The rule's paragraphs and the quoted explanation's, in order."""
    rule: list[str] = []
    notes: list[str] = []
    current: list[str] = []
    quoted = False

    def flush() -> None:
        if current:
            (notes if quoted else rule).append(plain(" ".join(current)))
            current.clear()

    for line in lines:
        stripped = line.strip()
        is_quote = stripped.startswith(">")
        body = stripped.lstrip(">").strip() if is_quote else stripped
        if not body or is_quote != quoted:
            flush()
            quoted = is_quote
        if body:
            current.append(body)
    flush()
    return rule, notes


def section(text: str) -> list[str]:
    lines = text.splitlines()
    try:
        start = lines.index(SECTION_START)
    except ValueError:
        raise ConvertError(f"heading not found in {SRD_FILE}: {SECTION_START!r}") from None
    try:
        end = lines.index(SECTION_END, start)
    except ValueError:
        raise ConvertError(f"heading not found in {SRD_FILE}: {SECTION_END!r}") from None
    return lines[start + 1 : end]


def abilities(text: str) -> list[dict]:
    entries: list[dict] = []
    headings: set[str] = set()
    heading = None
    body: list[str] = []

    def close() -> None:
        if heading is None:
            return
        fix = WEBSITE_FIXES.get(heading, {})
        name = fix.get("name", heading)
        rule, notes = paragraphs(body)
        if not rule:
            raise ConvertError(f"ability has no description: {heading}")
        description = "\n\n".join(rule + notes)
        for old, new in fix.get("text", {}).items():
            if old not in description:
                raise ConvertError(f"website fix no longer applies to {heading}: {old!r}")
            description = description.replace(old, new)
        entries.append({"_id": slug(name), "name": name, "description": description})

    # Intro text before the first heading is the playbook's, not an ability's.
    # Every heading in the section is an ability, whatever its level: the SRD
    # files Fortitude under "##" and the rest under "###".
    for line in section(text):
        match = HEADING.match(line)
        if match:
            close()
            heading, body = match.group(2), []
            headings.add(heading)
        elif heading is not None:
            body.append(line)
    close()

    if not entries:
        raise ConvertError(f"no abilities found under {SECTION_START!r}")
    unused = set(WEBSITE_FIXES) - headings
    if unused:
        raise ConvertError(f"website fix names no ability: {sorted(unused)[0]}")
    seen: set[str] = set()
    for entry in entries:
        if entry["_id"] in seen:
            raise ConvertError(f"two abilities share the id {entry['_id']}")
        seen.add(entry["_id"])
        for term in SETTING_NAMES:
            pattern = r"\b" + re.escape(term) + r"\b"
            if re.search(pattern, entry["name"] + "\n" + entry["description"], re.I):
                raise ConvertError(f"setting name {term!r} in ability {entry['name']}")
    return entries


def convert(checkout: Path, out: Path) -> int:
    source = checkout / SRD_FILE
    if not source.is_file():
        raise ConvertError(f"missing {SRD_FILE} in {checkout}")
    try:
        text = source.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise ConvertError(f"cannot read {source}: {error}") from None
    entries = abilities(text)
    out.mkdir(parents=True, exist_ok=True)
    data = json.dumps(entries, indent=2, ensure_ascii=False) + "\n"
    (out / "ability.json").write_text(data, encoding="utf-8", newline="\n")
    return len(entries)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("checkout", type=Path, help="a checkout of blades-in-the-dark-srd-content")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="the pack directory")
    args = parser.parse_args(argv)
    try:
        count = convert(args.checkout, args.out)
    except ConvertError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"Wrote {count} abilities to {args.out / 'ability.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
