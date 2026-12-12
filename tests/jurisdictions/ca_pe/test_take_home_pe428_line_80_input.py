"""PE428 (2025) line 80's input, as the Prince Edward Island take-home manifest part declares it.

Form text (Form PE428, CRA 5002-C): "Reduction for dependent children born in 2007 or later: Line
80: Number of dependent children (do not include a child on line 63410) Line 60999 multiplied by
$300 =". A salary-only caller has no such children, so a request that leaves the line out is read
as 0, and the step that reads it multiplies it. The real part is loaded under a test-local header
and form, as the take-home header is another part's."""

from __future__ import annotations

import shutil
from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_pe
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.text import read_artifact
from tax_engine.domain.errors import InvalidTextError
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_pe.catalog import PE428_DEPENDENT_CHILDREN_NUMBER_LINE_80
from tests.jurisdictions.ca_pe.credits_support import HEADER
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_kinds,
    prince_edward_island_packages,
    prince_edward_island_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-pe/pe428_dependent_children_number_line_80"
PRINTED_BASIS = (
    "Reduction for dependent children born in 2007 or later. Line 80: Number of dependent "
    "children (do not include a child on line 63410)"
)
PART = (
    Path(tax_engine.jurisdictions.ca_pe.__file__).parent
    / "manifests"
    / "2025"
    / "pe428_line_80_input.yaml"
)
FORM = """\
form:
  name: ca-pe/pe428
  required: true
  exports:
    - ca/total_income
capabilities: []
"""


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    (folder / "form.yaml").write_text(FORM)
    source = YamlJurisdictionSource(
        prince_edward_island_packages().roots(),
        prince_edward_island_kinds(),
        prince_edward_island_units(),
    )
    return source.load(folder)


def test_the_part_declares_the_one_optional_input_as_printed(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path)

    assert list(inputs_of(manifest)) == [IDENTIFIER]
    declaration = input_named(manifest, IDENTIFIER)
    assert not declaration.required
    assert declaration.basis == PRINTED_BASIS
    assert declaration.title == "Number of dependent children"
    assert declaration.reference == "80 box A"


def test_a_request_that_leaves_the_line_out_is_read_as_0(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(prince_edward_island_kinds().kind(IDENTIFIER))

    assert default is not None and default.value == Decimal("0")


def test_the_kind_is_a_registered_non_negative_count_kind() -> None:
    kind = prince_edward_island_kinds().kind(IDENTIFIER)

    assert kind is PE428_DEPENDENT_CHILDREN_NUMBER_LINE_80
    assert isinstance(kind, CountKind)
    assert non_negative(kind)


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = prince_edward_island_kinds().kind(IDENTIFIER)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
