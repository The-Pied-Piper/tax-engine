"""BC428 (2025) line 52's input, as the British Columbia take-home manifest part declares it.

Form text: 'Line 52 and line 58729: Allowable amount of medical expenses for other dependants
(use Worksheet BC428)' (5010-C). The line is an optional input, so a request that leaves it
out is read as blank, and the printed sum that reads it reads that blank as 0.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_bc
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_bc.support import (
    british_columbia_kinds,
    british_columbia_packages,
    british_columbia_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named

IDENTIFIER = "ca-bc/bc428_other_dependants_medical_expenses_line_52"
PART = (
    Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests/2025/bc428_line_52_input.yaml"
)
HEADER = """\
jurisdiction: CA-BC
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""


FORM_NAME = "ca-bc/bc428"


def _owner_form() -> str:
    """A declaration of the form the part names as owner of its inputs, exporting one input."""
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    name = part["form"]["name"]
    export = part["inputs"][0]["name"]
    return f"form:\n  name: {name}\n  required: true\n  exports: [{export}]\ncapabilities: []\n"


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    (folder / "form.yaml").write_text(_owner_form())
    shutil.copy(PART, folder / PART.name)
    source = YamlJurisdictionSource(
        british_columbia_packages().roots(), british_columbia_kinds(), british_columbia_units()
    )
    return source.load(folder)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_declares_only_this_optional_input() -> None:
    part = _part()

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["inputs"] == [
        {
            "name": "ca-bc/bc428_other_dependants_medical_expenses_line_52",
            "title": "Allowable amount of medical expenses for other dependants",
            "reference": "52",
            "unit": "ca/cad",
            "required": False,
            "whole_cents": True,
            "default": None,
            "basis": "Line 52 and line 58729: Allowable amount of medical expenses for "
            "other dependants "
            "(use Worksheet BC428)",
        }
    ]


def test_the_input_is_a_registered_non_negative_amount_kind() -> None:
    kind = british_columbia_kinds().kind(IDENTIFIER)

    assert non_negative(kind)


def test_a_request_that_leaves_out_the_line_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(british_columbia_kinds().kind(IDENTIFIER))

    assert not declaration.required
    assert default is not None and default.is_blank
