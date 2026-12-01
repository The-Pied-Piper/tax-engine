"""The Ontario take-home manifest's T1 taxable income inputs a salary-only caller does not give:
lines 24400 to 25600 except 25500, the nine lines that are inputs among the ten that line 68 and
line 25700 add.

T1 lines 58 to 67 (5006-R page 5): line 24400, 24900, 25000, 25100, 25200, 25300, 25395, 25400,
25500 and 25600. A salary-only caller has none of them, so each is an optional input left blank,
and the line 25700 part reads a blank as 0. Line 25500 (line 66, Northern residents deductions) is
not an input: it is computed from Form T2222's line 19
(`t1_deductions_from_net_income_line_25500.yaml`).

The real part is loaded under a test-local header, as the take-home header is another part's.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.manifest import Manifest
from tax_engine.registrations import JURISDICTIONS, artifact_kinds, units
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

PART = "t1_deductions_from_net_income_line_25700_inputs.yaml"
LINES = {
    "24400": (
        "58",
        "Canadian Armed Forces personnel and police deduction (box 43 of all T4 slips)",
    ),
    "24900": (
        "59",
        "Security options deductions (boxes 39, 41, 91 and 92 of all T4 slips or see Form T1212)",
    ),
    "25000": (
        "60",
        "Other payments deduction (enter the amount from line 14700 if you did not enter an amount "
        "on line 14600; otherwise, use Federal Worksheet)",
    ),
    "25100": ("61", "Limited partnership losses of other years"),
    "25200": ("62", "Non-capital losses of other years"),
    "25300": ("63", "Net capital losses of other years"),
    "25395": (
        "64",
        "Capital gains deduction for qualifying business transfers or qualifying cooperative "
        "conversions (complete Form T2048)",
    ),
    "25400": ("65", "Capital gains deduction (complete Form T657)"),
    "25600": ("67", "Additional deductions (specify):"),
}
NAMES = {line: f"ca/t1_line_{line}" for line in LINES}
HEADER = """\
jurisdiction: CA-ON
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
FORM = (
    "form:\n  name: ca/t1_deductions_from_net_income\n  required: true\n  exports:\n"
    + "".join(f"    - {name}\n" for name in NAMES.values())
    + "capabilities: []\n"
)


def _manifest(take_home_service: TakeHomeService, tmp_path: Path) -> Manifest:
    """The temporary take-home folder the shared builder writes, loaded as a manifest."""
    take_home_service(HEADER, FORM, PART)
    folder = tmp_path / "manifests" / "2025"
    return YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), units()).load(folder)


def test_the_part_declares_exactly_the_nine_input_lines(
    take_home_service: TakeHomeService, tmp_path: Path
) -> None:
    inputs = inputs_of(_manifest(take_home_service, tmp_path))

    assert {name for name in inputs if name.startswith("ca/t1_line_")} == set(NAMES.values())


@pytest.mark.parametrize("line", LINES)
def test_a_request_that_leaves_out_the_line_is_read_as_blank(
    take_home_service: TakeHomeService, tmp_path: Path, line: str
) -> None:
    kinds = artifact_kinds()
    declaration = input_named(_manifest(take_home_service, tmp_path), NAMES[line])
    default = declaration.default_artifact(kinds.kind(NAMES[line]))
    form_line, label = LINES[line]

    assert not declaration.required
    assert declaration.reference == line
    assert declaration.basis == f"Line {form_line} and line {line}: {label}"
    assert default is not None and default.is_blank
    assert non_negative(kinds.kind(NAMES[line]))
