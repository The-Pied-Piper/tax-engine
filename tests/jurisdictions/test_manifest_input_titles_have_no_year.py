"""No input title in a shipped manifest part or shared form file names a tax year.

Manifests are reused across tax years until a form materially changes, so a title such as "in
2025" would read wrongly on a 2026 return. A birth-year threshold the form prints ("born in 1960
or earlier") is not the tax year and stays as printed.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

import tax_engine.jurisdictions

ROOT = Path(tax_engine.jurisdictions.__file__).parent
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
BIRTH_YEAR = re.compile(r"\bborn in (?:19|20)\d{2}\b")


def _titles_with_a_year() -> list[str]:
    found: list[str] = []
    for part in sorted(ROOT.rglob("*.yaml")):
        loaded = yaml.safe_load(part.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            continue
        for declared in loaded.get("inputs") or []:
            if not isinstance(declared, dict):
                continue
            title = declared.get("title")
            if isinstance(title, str) and YEAR.search(BIRTH_YEAR.sub("", title)):
                found.append(f"{part.relative_to(ROOT)}: {title}")
    return found


def test_no_input_title_names_a_tax_year() -> None:
    assert _titles_with_a_year() == []
