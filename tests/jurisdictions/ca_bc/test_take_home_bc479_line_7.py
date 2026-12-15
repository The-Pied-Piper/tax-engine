"""BC479 (2025) line 7, the threshold, as the British Columbia take-home manifest part wires it.

Form text (Form BC479, CRA 5010-TC, read 2026-11-14): "Line 7: If you had a spouse or common-law
partner on December 31, 2025, enter $18,000. If not, enter $15,000." The T1's spouse answer
chooses between the `ca-bc/sales_tax_credit_threshold_spouse` and `ca-bc/sales_tax_credit_threshold`
datasets, each claimed whole through core/credit_amount, so line 7 is the same at every salary.

The manifest part is loaded from the package. The header and the form's export are made up here,
because the shared scaffold owns them. The service is built here over the British Columbia package
list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_bc
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca_bc.catalog import BC479_THRESHOLD_LINE_7
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_bc.support import (
    british_columbia_capabilities,
    british_columbia_kinds,
    british_columbia_packages,
    british_columbia_parameter_parsers,
    british_columbia_units,
)
from tests.kinds import non_negative

D = Decimal
PART_PATH = (
    Path(tax_engine.jurisdictions.ca_bc.__file__).parent
    / "manifests"
    / "2025"
    / "bc479_line_7.yaml"
)
KIND = "ca-bc/bc479_threshold_line_7"

HEADER = dedent("""\
    jurisdiction: CA-BC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-bc/bc479
      required: true
      exports:
        - ca-bc/bc479_threshold_line_7
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(
        (*form_parts("t1_lines_copied_by_provinces"), PART_PATH), start=2
    ):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**british_columbia_packages().roots(), Namespace("ca-bc"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, british_columbia_kinds(), british_columbia_units()),
        YamlParameterSource(
            british_columbia_packages().roots(),
            british_columbia_parameter_parsers(),
            british_columbia_units(),
        ),
        british_columbia_capabilities(),
    )


def line_7(tmp_path: Path, partner: int | None) -> Decimal:
    given = (
        () if partner is None else (Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, partner),)
    )
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025, given)
    )
    (sheet,) = worksheets["ca-bc/bc479"]
    return sheet.get(BC479_THRESHOLD_LINE_7).value


@pytest.mark.parametrize(
    ("partner", "threshold"), [(1, "18000.00"), (0, "15000.00"), (None, "15000.00")]
)
def test_line_7_is_18000_with_a_partner_and_15000_without(
    tmp_path: Path, partner: int | None, threshold: str
) -> None:
    assert line_7(tmp_path, partner) == D(threshold)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART_PATH.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_the_answer_the_two_printed_amounts_and_the_choice() -> None:
    count = "ca-bc/bc479_spouse_or_common_law_partner_on_december_31"
    assert _part() == {
        "form": {"name": "ca-bc/bc479"},
        "capabilities": [
            {
                "name": "core/first_record_count",
                "title": "Spouse or common-law partner on December 31",
                "consumes": {
                    "records": "ca/t1_lines_copied_by_provinces."
                    "spouse_or_common_law_partner_on_december_31_checked"
                },
                "produces": {"output": count},
            },
            {
                "name": "core/credit_amount",
                "title": "Printed threshold without a spouse or common-law partner",
                "unit": "ca/cad",
                "params": {"amount": "ca-bc/sales_tax_credit_threshold"},
                "produces": {"output": "ca-bc/bc479_threshold_without_spouse"},
            },
            {
                "name": "core/credit_amount",
                "title": "Printed threshold with a spouse or common-law partner",
                "unit": "ca/cad",
                "params": {"amount": "ca-bc/sales_tax_credit_threshold_spouse"},
                "produces": {"output": "ca-bc/bc479_threshold_with_spouse"},
            },
            {
                "name": "core/choose_by_count",
                "reference": "7",
                "unit": "ca/cad",
                "consumes": {
                    "count": count,
                    "when_none": "ca-bc/bc479_threshold_without_spouse",
                    "when_any": "ca-bc/bc479_threshold_with_spouse",
                },
                "produces": {"output": KIND},
            },
        ],
    }


def test_line_7_is_a_registered_non_negative_amount_kind() -> None:
    kind = british_columbia_kinds().kind(KIND)

    assert kind is BC479_THRESHOLD_LINE_7
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
