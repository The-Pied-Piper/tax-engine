"""AB428 (2025) line 19, the spouse's or common-law partner's net income.

Form text (Form AB428, CRA 5009-c-25e.txt): "Line 19: Your spouse's or common-law partner's net
income from line 23600 of their return". It is the figure Schedule 5 line 4 asks for, so line 19
reads Schedule 5's export (`ca/schedule_5.spouse_net_income_line_4_if_spouse`) and never asks
again. It is signed, and a request that gives no figure leaves it blank.

The manifest part is loaded from the package, beside the real Schedule 5 and the T1 forms it reads.
The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_ab.catalog import AB428_SPOUSE_NET_INCOME_LINE_19
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_ab.conftest import TakeHomeService

D = Decimal
PARTS = (
    *form_part_names(
        "schedule_5",
        "schedule_8",
        "t2204",
        "t1_employment_income",
        "t1_taxable_income",
        "t1_lines_copied_by_provinces",
        "schedule_9",
    ),
    "ab428_line_19.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-AB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-ab/ab428_credits
      required: true
      exports:
        - ca-ab/ab428_spouse_net_income_line_19
    """)


def line_19(
    take_home_service: TakeHomeService, partner: str | None, spouse: int = 1
) -> Decimal | None:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(
            Artifact(
                artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), spouse
            )
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-AB"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-ab/ab428_credits"]
    artifact = sheet.get(AB428_SPOUSE_NET_INCOME_LINE_19)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize("partner", ["0", "20000.50", "-500"])
def test_line_19_is_the_partner_net_income_schedule_5_holds(
    take_home_service: TakeHomeService, partner: str
) -> None:
    assert line_19(take_home_service, partner) == D(partner)


def test_line_19_is_blank_when_no_partner_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_19(take_home_service, None) is None


def test_line_19_is_blank_when_the_partner_net_income_comes_without_a_spouse_answer(
    take_home_service: TakeHomeService,
) -> None:
    assert line_19(take_home_service, "20000", spouse=0) is None
