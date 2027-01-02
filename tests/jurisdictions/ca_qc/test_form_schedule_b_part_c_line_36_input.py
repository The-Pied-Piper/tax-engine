"""The Schedule B Part C line 36 input (2025), as the Quebec take-home manifest part declares it.

Revenu Quebec TP-1.D.B-V (2025-12), Schedule B, Part C (page 2), line 36: "Medical expenses (see
line 381 in the guide)". The guide (TP-1.G-V, 2025-12, page 50, line 381) says: "you can enter any
part of your or your spouse's medical expenses that is more than 3% of your income (line 275)", and
lists the premium payable under the Quebec prescription drug insurance plan among the eligible
expenses. The engine adds that premium itself (Schedule K), so this optional input is the filer's
other medical expenses and EXCLUDES the premium; a request that leaves it out is read as blank, and
line 36 reads the blank as 0.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yaml

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_B_MEDICAL_EXPENSES_LINE_36
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import FORM, LINE_36_INPUT
from tests.jurisdictions.ca_qc.support import quebec_kinds, quebec_packages, quebec_units
from tests.kinds import non_negative
from tests.manifest_support import input_named

IDENTIFIER = SCHEDULE_B_MEDICAL_EXPENSES_LINE_36.identifier
PRINTED = "Medical expenses (see line 381 in the guide)"
PART = QUEBEC_PARTS / LINE_36_INPUT
HEADER = """\
jurisdiction: CA-QC
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
FORM_DECLARATION = f"""\
form:
  name: {FORM}
  required: true
  exports:
    - {IDENTIFIER}
capabilities: []
"""


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "00_header.yaml").write_text(HEADER)
    (folder / "01_form.yaml").write_text(FORM_DECLARATION)
    shutil.copy(PART, folder / PART.name)
    source = YamlJurisdictionSource(quebec_packages().roots(), quebec_kinds(), quebec_units())
    return source.load(folder)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_declares_only_the_optional_line_36_input_with_the_printed_words() -> None:
    part = _part()

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    (declaration,) = part["inputs"]
    assert declaration == {
        "name": IDENTIFIER,
        "title": PRINTED,
        "reference": "36",
        "unit": "ca/cad",
        "required": False,
        "default": None,
        "basis": PRINTED,
    }


def test_the_amount_is_a_registered_non_negative_amount() -> None:
    kind = quebec_kinds().kind(IDENTIFIER)

    assert IDENTIFIER == "ca-qc/schedule_b_medical_expenses_line_36"
    assert kind is SCHEDULE_B_MEDICAL_EXPENSES_LINE_36
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_a_request_that_leaves_out_the_amount_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(quebec_kinds().kind(IDENTIFIER))

    assert not declaration.required
    assert default is not None and default.is_blank
