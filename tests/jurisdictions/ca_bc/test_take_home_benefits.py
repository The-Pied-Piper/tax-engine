"""The British Columbia renters credit is listed in the take-home answer as T1 line 47900."""

from __future__ import annotations

from decimal import Decimal as D

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.take_home import FigureReference
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_bc.catalog import BC479_RENTERS_MONTHS_LINE_37
from tests.manifest_support import real_manifest


@pytest.mark.parametrize(
    ("salary", "months", "credit"),
    [(70000, 12, "308.58"), (20000, 12, "400.00"), (20000, 0, "0.00")],
)
def test_the_british_columbia_renters_credit_is_listed_in_line_47900(
    salary: int, months: int, credit: str
) -> None:
    manifest = real_manifest("CA-BC")
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-BC"),
            2025,
            (
                Artifact(EMPLOYMENT_INCOME, D(salary)),
                Artifact(BC479_RENTERS_MONTHS_LINE_37, months),
            ),
        )
    )
    got = FigureReference("ca/t1_tax_and_credits", "ca/provincial_credits_line_47900").read_benefit(
        sheets, manifest.kinds
    )
    assert str(got.amount) == credit
    assert got.reference == "47900"
