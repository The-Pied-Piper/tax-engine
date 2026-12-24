"""MB479 (2025) line 9's optional yes or no input, as the Manitoba take-home manifest part
declares it.

Manitoba guide 5007-PC (Form MB479, Personal tax credit): "You cannot claim the personal tax credit
for a spouse or common-law partner who was confined to a prison or a similar institution at the end
of the year and was there for six months or more during the year". The input is the filer's answer:
1 for yes, 0 or blank for no. A request that leaves it out is read as blank, and the line 9 steps
read that blank as 0 (the line 9 test pins them). The one claim per couple answer is line 7's.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_mb.support import (
    manitoba_kinds,
    manitoba_packages,
    manitoba_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named

PART = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / (
    "manifests/2025/mb479_line_9_inputs.yaml"
)
HEADER = """\
jurisdiction: CA-MB
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
CONFINED = "ca-mb/mb479_spouse_confined_to_institution_line_9"
BULLET = (
    "You cannot claim the personal tax credit for a spouse or common-law partner who was "
    "confined to a prison or a similar institution at the end of the year and was there for six "
    "months or more during the year"
)


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    form = {
        "form": {"name": "ca-mb/mb479", "required": True, "exports": [CONFINED]},
        "capabilities": [],
    }
    (folder / "form.yaml").write_text(yaml.safe_dump(form), encoding="utf-8")
    source = YamlJurisdictionSource(manitoba_packages().roots(), manitoba_kinds(), manitoba_units())
    return source.load(folder)


def test_the_part_declares_only_the_optional_confined_answer_as_printed() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["inputs"] == [
        {
            "name": CONFINED,
            "title": "Your spouse or common-law partner was confined to a prison or a similar "
            "institution at the end of the year and was there for six months or more during the "
            "year (1 for yes, 0 for no)",
            "reference": "9",
            "required": False,
            "default": None,
            "basis": BULLET,
        }
    ]


def test_the_answer_is_a_registered_non_negative_count_left_blank_by_default(
    tmp_path: Path,
) -> None:
    kind = manitoba_kinds().kind(CONFINED)
    declaration = input_named(_manifest(tmp_path), CONFINED)
    default = declaration.default_artifact(kind)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)
    assert not declaration.required
    assert default is not None and default.is_blank
