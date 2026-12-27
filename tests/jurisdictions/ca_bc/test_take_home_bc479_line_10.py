"""BC479 (2025) line 10, the additional credit for a spouse or common-law partner.

Form text (Form BC479, CRA 5010-TC): "Line 10 and line 60350: Additional credit for your spouse or
common-law partner Claim $75". The T1's one yes or no answer for a partner on December 31 (1 or 0,
a blank read as 0) is read and the printed $75 is claimed by it: 75.00 with
a partner, 0.00 without.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent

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
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import SPOUSE_NET_INCOME_LINE_4
from tax_engine.jurisdictions.ca_bc.catalog import BC479_SPOUSE_CREDIT_LINE_10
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
BC_PARTS = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests" / "2025"
PARTS = (
    *form_parts(
        "schedule_8",
        "schedule_5",
        "schedule_6",
        "t1_taxable_income",
        "t1_employment_income",
        "t1_lines_copied_by_provinces",
    ),
    BC_PARTS / "bc479_line_1.yaml",
    BC_PARTS / "bc479_line_2.yaml",
    BC_PARTS / "bc479_line_3.yaml",
    BC_PARTS / "bc479_line_4.yaml",
    BC_PARTS / "bc479_line_5.yaml",
    BC_PARTS / "bc479_line_1_column_2.yaml",
    BC_PARTS / "bc479_spouse_or_common_law_partner.yaml",
    BC_PARTS / "bc479_line_2_column_2.yaml",
    BC_PARTS / "bc479_line_3_column_2.yaml",
    BC_PARTS / "bc479_line_4_column_2.yaml",
    BC_PARTS / "bc479_line_5_column_2.yaml",
    BC_PARTS / "bc479_line_6.yaml",
    BC_PARTS / "bc479_exclusions_input.yaml",
    BC_PARTS / "bc479_exclusions_check.yaml",
    BC_PARTS / "bc479_line_10.yaml",
)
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
        - ca-bc/bc479_renters_credit_not_barred
        - ca-bc/bc479_spouse_credit_line_10
    """)


def _line_10(tmp_path: Path, partner: int | None) -> Decimal:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(PARTS, start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**british_columbia_packages().roots(), Namespace("ca-bc"): tmp_path}
    service = TaxComputationService(
        YamlJurisdictionSource(roots, british_columbia_kinds(), british_columbia_units()),
        YamlParameterSource(
            british_columbia_packages().roots(),
            british_columbia_parameter_parsers(),
            british_columbia_units(),
        ),
        british_columbia_capabilities(),
    )
    given = (
        Artifact(EMPLOYMENT_INCOME, D("0")),
        *(
            ()
            if partner is None
            else (
                Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, partner),
                Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)),
            )
        ),
    )
    worksheets = service.compute(TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025, given))
    (sheet,) = worksheets["ca-bc/bc479"]
    return sheet.get(BC479_SPOUSE_CREDIT_LINE_10).value


@pytest.mark.parametrize(("partner", "line_10"), [(1, "75.00"), (0, "0.00"), (None, "0.00")])
def test_line_10_is_75_with_a_partner_and_0_without(
    tmp_path: Path, partner: int | None, line_10: str
) -> None:
    assert _line_10(tmp_path, partner) == D(line_10)


def test_the_part_is_the_printed_amount_and_its_product_with_the_answer() -> None:
    part = yaml.safe_load((BC_PARTS / "bc479_line_10.yaml").read_text(encoding="utf-8"))
    claim = "ca-bc/bc479_spouse_credit_claim_line_10"
    count = "ca-bc/bc479_spouse_or_common_law_partner"
    before = "ca-bc/bc479_spouse_credit_before_exclusions_line_10"
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Printed additional credit for a spouse or common-law partner",
            "unit": "ca/cad",
            "params": {"amount": "ca-bc/sales_tax_credit_spouse"},
            "produces": {"output": claim},
        },
        {
            "name": "core/times_count",
            "title": "Additional credit for a spouse or common-law partner before the conditions "
            "that bar it",
            "unit": "ca/cad",
            "params": {"rounding": "ca-bc/cent_rounding"},
            "consumes": {
                "amount": claim,
                "count": count,
            },
            "produces": {"output": before},
        },
        {
            "name": "core/times_count",
            "title": "Additional credit for your spouse or common-law partner",
            "reference": "10",
            "unit": "ca/cad",
            "params": {"rounding": "ca-bc/cent_rounding"},
            "consumes": {"amount": before, "count": "ca-bc/bc479_spouse_credit_not_barred"},
            "produces": {"output": "ca-bc/bc479_spouse_credit_line_10"},
        },
    ]


def test_line_10_is_a_registered_non_negative_amount_kind() -> None:
    kind = british_columbia_kinds().kind("ca-bc/bc479_spouse_credit_line_10")

    assert kind is BC479_SPOUSE_CREDIT_LINE_10
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
