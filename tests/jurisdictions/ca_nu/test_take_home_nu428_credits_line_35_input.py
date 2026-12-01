"""NU428 (2025) line 35's input, as the Nunavut take-home manifest part declares it.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 35 and line 58600: Tuition, education, and
textbook amounts transferred from a child or grandchild". A salary-only caller has none, so a
request that leaves the line out is read as blank. The real part is loaded under a test-local
header and form, as the take-home header is another part.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import tax_engine.jurisdictions.ca_nu
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU428_TUITION_EDUCATION_AND_TEXTBOOK_AMOUNTS_TRANSFERRED_LINE_35,
)
from tests.jurisdictions.ca_nu.credits_support import HEADER
from tests.jurisdictions.ca_nu.support import (
    nunavut_kinds,
    nunavut_packages,
    nunavut_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-nu/nu428_tuition_education_and_textbook_amounts_transferred_line_35"
PRINTED_BASIS = (
    "Line 35 and line 58600: Tuition, education, and textbook amounts "
    "transferred from a child or grandchild"
)
PART = (
    Path(tax_engine.jurisdictions.ca_nu.__file__).parent
    / "manifests"
    / "2025"
    / "nu428_credits_line_35_input.yaml"
)
FORM = """\
form:
  name: ca-nu/nu428_credits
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
        nunavut_packages().roots(),
        nunavut_kinds(),
        nunavut_units(),
    )
    return source.load(folder)


def test_the_part_declares_the_one_optional_input_as_printed(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path)

    assert list(inputs_of(manifest)) == [IDENTIFIER]
    declaration = input_named(manifest, IDENTIFIER)
    assert not declaration.required
    assert declaration.basis == PRINTED_BASIS
    assert (
        declaration.title
        == "Tuition, education, and textbook amounts transferred from a child or grandchild"
    )
    assert declaration.reference == "35"
    assert declaration.unit == "ca/cad"


def test_a_request_that_leaves_the_line_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(nunavut_kinds().kind(IDENTIFIER))

    assert default is not None and default.is_blank


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_TUITION_EDUCATION_AND_TEXTBOOK_AMOUNTS_TRANSFERRED_LINE_35
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
