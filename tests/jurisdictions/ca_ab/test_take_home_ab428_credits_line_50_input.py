"""AB428 (2025) line 50's input, as the Alberta take-home manifest part declares it.

Form text (Form AB428, CRA 5009-c-25e.txt): "Line 50 and line 58729: Allowable amount of medical
expenses for other dependants (use Worksheet AB428)". A salary-only caller has none, so a request
that leaves the line out is read as blank. The real part is loaded under a test-local header, as
the take-home header is another part's.
"""

from __future__ import annotations

import shutil
from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ab
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_ab.conftest import TakeHomeService
from tests.jurisdictions.ca_ab.support import alberta_kinds, alberta_packages, alberta_units
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-ab/ab428_allowable_medical_expenses_for_other_dependants_line_50"
PRINTED_BASIS = (
    "Line 50 and line 58729: Allowable amount of medical expenses for other dependants "
    "(use Worksheet AB428)"
)
PART = (
    Path(tax_engine.jurisdictions.ca_ab.__file__).parent
    / "manifests"
    / "2025"
    / "ab428_credits_line_50_input.yaml"
)
HEADER = """\
jurisdiction: CA-AB
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""

FORM = """\
form:
  name: ca-ab/ab428_credits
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
    source = YamlJurisdictionSource(alberta_packages().roots(), alberta_kinds(), alberta_units())
    return source.load(folder)


def test_the_part_declares_the_one_optional_input_as_printed(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path)

    assert list(inputs_of(manifest)) == [IDENTIFIER]
    declaration = input_named(manifest, IDENTIFIER)
    assert not declaration.required
    assert declaration.basis == PRINTED_BASIS
    assert (
        declaration.title
        == "Allowable amount of medical expenses for other dependants (use Worksheet AB428)"
    )
    assert declaration.reference == "50"
    assert declaration.unit == "ca/cad"
    assert declaration.whole_cents


def test_a_request_that_leaves_the_line_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(alberta_kinds().kind(IDENTIFIER))

    assert default is not None and default.is_blank


SERVICE_FORM = f"""\
form:
  name: ca-ab/ab428_credits
  required: true
  exports:
    - {IDENTIFIER}
"""


@pytest.mark.parametrize("figure", ["1000.005", "5000.004"])
def test_a_figure_with_a_fraction_of_a_cent_is_refused(
    take_home_service: TakeHomeService, figure: str
) -> None:
    given = Artifact(alberta_kinds().kind(IDENTIFIER), Decimal(figure))

    with pytest.raises(SubCentAmountError, match=f"{IDENTIFIER} must be in whole cents"):
        take_home_service(HEADER, SERVICE_FORM, PART.name).compute(
            TaxCalculationRequest(JurisdictionCode("CA-AB"), 2025, (given,))
        )
