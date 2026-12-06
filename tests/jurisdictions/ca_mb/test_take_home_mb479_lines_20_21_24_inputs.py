"""MB479 (2025) lines 20, 21 and 24's inputs, as the Manitoba take-home manifest part declares them.

Form MB479 (CRA 5007-TC), page 2, "Homeowners Affordability Tax Credit": "Line 20 and line 61120:
School taxes (total of column C above)"; "Line 21 and line 61140: Homeowners affordability tax
credit advance shown on your property tax statement (if not received, enter "0") or amount credited
to your municipal property tax account for a late-designation of your principal residence."; "Line
24: Number of days at address (total of column B above) Line 61163 divided by 365 =". Each is an
optional input taken as the form takes it, a column total. Lines 20 and 21 default to blank, which
the steps that read them take as 0; line 24 defaults to "0", as the other count inputs do, so a
filer who gives school taxes but no days claims nothing. The steps are tested in
`test_take_home_mb479_lines_22_to_28.py`.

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

SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
ADVANCE = "ca-mb/mb479_homeowners_advance_line_21"
DAYS = "ca-mb/mb479_days_at_address_line_24"
PART = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / (
    "manifests/2025/mb479_lines_20_21_24_inputs.yaml"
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


def test_the_part_declares_the_three_optional_inputs_of_lines_20_21_and_24() -> None:
    part = _part()

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["inputs"] == [
        {
            "name": SCHOOL_TAXES,
            "title": "School taxes",
            "reference": "20",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "basis": "Line 20 and line 61120: School taxes (total of column C above)",
        },
        {
            "name": ADVANCE,
            "title": "Homeowners affordability tax credit advance",
            "reference": "21",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "basis": (
                "Line 21 and line 61140: Homeowners affordability tax credit advance shown on "
                'your property tax statement (if not received, enter "0") or amount credited to '
                "your municipal property tax account for a late-designation of your principal "
                "residence."
            ),
        },
        {
            "name": DAYS,
            "title": "Number of days at address",
            "reference": "24",
            "maximum": "days_in_tax_year",
            "required": False,
            "default": "0",
            "basis": "Line 24: Number of days at address (total of column B above) Line 61163",
        },
    ]


def test_each_input_is_a_non_negative_amount_kind() -> None:
    for identifier in (SCHOOL_TAXES, ADVANCE, DAYS):
        assert non_negative(manitoba_kinds().kind(identifier)), identifier


def test_a_request_that_leaves_them_out_reads_lines_20_and_21_as_blank_and_line_24_as_0(
    tmp_path: Path,
) -> None:
    manifest = _manifest(tmp_path)
    inputs = {i: input_named(manifest, i) for i in (SCHOOL_TAXES, ADVANCE, DAYS)}
    kinds = manitoba_kinds()
    defaults = {
        identifier: inputs[identifier].default_artifact(kinds.kind(identifier))
        for identifier in (SCHOOL_TAXES, ADVANCE, DAYS)
    }

    assert not any(inputs[identifier].required for identifier in defaults)
    school, advance, days = defaults[SCHOOL_TAXES], defaults[ADVANCE], defaults[DAYS]
    assert school is not None and school.is_blank
    assert advance is not None and advance.is_blank
    assert days is not None and not days.is_blank
    assert str(days.value) == "0"
