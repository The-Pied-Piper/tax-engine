"""MB479 (2025) lines 30 and 37's inputs, as the Manitoba take-home manifest part declares them.

Form MB479 (CRA 5007-TC), page 3, "Renters affordability tax credit": "Line 30 and line 61165: Rent
paid (total of column B above)"; "Line 37 and line 61167: Number of months (total of column C
above)". Each is an optional input taken as the form takes it, a column total, and defaults to "0",
as the other count inputs do, so a filer who gives neither claims nothing. The steps are tested in
`test_take_home_mb479_lines_30_to_40.py`.

The real part is loaded under a test-local header over the Manitoba package list of `support.py`.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_mb.support import (
    manitoba_kinds,
    manitoba_packages,
    manitoba_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named

RENT = "ca-mb/mb479_rent_paid_line_30"
MONTHS = "ca-mb/mb479_months_rented_line_37"
PART = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / (
    "manifests/2025/mb479_lines_30_37_inputs.yaml"
)
HEADER = """\
jurisdiction: CA-MB
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""

FORM = """\
form:
  name: ca-mb/mb479
  required: true
  exports:
    - ca/total_income
capabilities: []
"""


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    (folder / "form.yaml").write_text(FORM)
    shutil.copy(PART, folder / PART.name)
    source = YamlJurisdictionSource(manitoba_packages().roots(), manitoba_kinds(), manitoba_units())
    return source.load(folder)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_declares_the_two_optional_inputs_of_lines_30_and_37() -> None:
    part = _part()

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["inputs"] == [
        {
            "name": RENT,
            "title": "Rent paid",
            "reference": "30",
            "unit": "ca/cad",
            "required": False,
            "default": "0",
            "basis": "Line 30 and line 61165: Rent paid (total of column B above)",
        },
        {
            "name": MONTHS,
            "title": "Number of months",
            "reference": "37",
            "unit": "ca/cad",
            "required": False,
            "default": "0",
            "basis": "Line 37 and line 61167: Number of months (total of column C above)",
        },
    ]


def test_each_input_is_a_non_negative_amount_kind() -> None:
    for identifier in (RENT, MONTHS):
        assert non_negative(manitoba_kinds().kind(identifier)), identifier


def test_a_request_that_leaves_them_out_reads_both_as_0(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path)
    kinds = manitoba_kinds()

    for identifier in (RENT, MONTHS):
        declared = input_named(manifest, identifier)
        default = declared.default_artifact(kinds.kind(identifier))

        assert not declared.required
        assert default is not None and not default.is_blank
        assert str(default.value) == "0"
