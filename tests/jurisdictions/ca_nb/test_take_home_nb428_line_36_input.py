"""NB428 (2025) line 36's input, as the New Brunswick take-home manifest part declares.

Form text (Form NB428, CRA 5004-C): "Line 36 and line 58600: Tuition amounts transferred from a
child or grandchild". The figure is a dollar amount entered on the line, so it is taken as one
optional input, and a request that leaves the line out is read as blank. The amount is
non-negative and a whole number of cents: the form prints no floor or maximum on the line. Guide
5004-PC (line 58600) caps each student's transfer at $5,000 less their own claim, per student, which
one total cannot apply.

The real part is loaded under a test-local header, as the take-home header is another part's.
New Brunswick is not yet listed in the registrations, so the source is built over the New
Brunswick package list of `support.py`.
"""

from __future__ import annotations

import shutil
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_nb.catalog import (
    NB428_TUITION_AMOUNTS_TRANSFERRED_FROM_CHILD_OR_GRANDCHILD_LINE_36,
)
from tests.jurisdictions.ca_nb.support import (
    new_brunswick_capabilities,
    new_brunswick_kinds,
    new_brunswick_packages,
    new_brunswick_parameter_parsers,
    new_brunswick_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named

KIND = NB428_TUITION_AMOUNTS_TRANSFERRED_FROM_CHILD_OR_GRANDCHILD_LINE_36
IDENTIFIER = KIND.identifier
PRINTED_BASIS = "Line 36 and line 58600: Tuition amounts transferred from a child or grandchild"
PART = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / (
    "manifests/2025/nb428_line_36_input.yaml"
)
HEADER = """\
jurisdiction: CA-NB
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    declared = yaml.safe_load(PART.read_text(encoding="utf-8"))
    exports = "".join(f"    - {each['name']}\n" for each in declared["inputs"])
    (folder / "form.yaml").write_text(
        f"form:\n  name: {declared['form']['name']}\n  required: true\n  exports:\n{exports}"
        "capabilities: []\n"
    )
    source = YamlJurisdictionSource(
        new_brunswick_packages().roots(), new_brunswick_kinds(), new_brunswick_units()
    )
    return source.load(folder)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_a_request_that_leaves_out_line_36_is_read_as_blank(tmp_path: Path) -> None:
    kinds = new_brunswick_kinds()
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(kinds.kind(IDENTIFIER))
    assert not declaration.required
    assert declaration.basis == PRINTED_BASIS
    assert default is not None and default.is_blank


@pytest.mark.parametrize("figure", ["1000.005", "250.254"])
def test_a_figure_with_a_fraction_of_a_cent_is_refused(tmp_path: Path, figure: str) -> None:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER)
    (folder / "01_form.yaml").write_text(
        f"form:\n  name: ca-nb/nb428_tax\n  required: true\n  exports:\n    - {IDENTIFIER}\n"
        "capabilities: []\n"
    )
    shutil.copy(PART, folder / f"02_{PART.name}")
    service = TaxComputationService(
        YamlJurisdictionSource(
            {**new_brunswick_packages().roots(), Namespace("ca-nb"): tmp_path},
            new_brunswick_kinds(),
            new_brunswick_units(),
        ),
        YamlParameterSource(
            new_brunswick_packages().roots(),
            new_brunswick_parameter_parsers(),
            new_brunswick_units(),
        ),
        new_brunswick_capabilities(),
    )
    given = Artifact(new_brunswick_kinds().kind(IDENTIFIER), Decimal(figure))

    with pytest.raises(SubCentAmountError, match=f"{IDENTIFIER} must be in whole cents"):
        service.compute(TaxCalculationRequest(JurisdictionCode("CA-NB"), 2025, (given,)))


def test_the_tuition_amounts_transferred_line_36_is_a_non_negative_amount_kind() -> None:
    kind = new_brunswick_kinds().kind(IDENTIFIER)

    assert IDENTIFIER == "ca-nb/nb428_tuition_amounts_transferred_from_child_or_grandchild_line_36"
    assert kind is KIND
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert Artifact(kind, Decimal("1234.56")) is not None


def test_the_part_declares_the_input_with_its_unit_reference_and_title() -> None:
    part = _part()

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-nb/nb428_tax"}
    assert part["inputs"] == [
        {
            "name": IDENTIFIER,
            "title": "Tuition amounts transferred from a child or grandchild",
            "reference": "36",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": PRINTED_BASIS,
        }
    ]
    assert list(part["inputs"][0]) == [
        "name",
        "title",
        "reference",
        "unit",
        "required",
        "default",
        "whole_cents",
        "basis",
    ]
