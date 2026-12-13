"""ON428 (2025) line 18, the total of lines 9 to 17, as the Ontario take-home manifest wires it.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 18: Add lines 9, 10, 13, 16, and 17."

Line 18 is a `core/sum` over the parts it reads: line 9, the basic personal amount
(`ca-on/basic_personal_amount`), line 10, the age amount, and line 13, the spouse or common-law
partner amount, and line 16, the amount for an eligible dependant, each blank where no partner or
dependant net income is given and read as 0. Line 17 is left out: no caregiver amount is built. The
line 18 total is the same at every salary, because lines 9, 13 and 16 are.

The temporary form declares both the line 9 export and the line 18 export. The real line 9 part and
the real line 18 part are composed beside a test-local header and form declaration.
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
from tax_engine.jurisdictions.ca_on.catalog import ON428_PERSONAL_AMOUNTS_SUBTOTAL_LINE_18
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART_LINE_9 = "on428_line_9.yaml"
PART_LINE_18 = "on428_line_18.yaml"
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
    PART_LINE_9,
    "on428_line_11.yaml",
    "on428_line_12.yaml",
    "on428_line_13.yaml",
    "on428_line_14.yaml",
    "on428_line_15.yaml",
    "on428_line_16.yaml",
    "on428_line_10_worksheet_lines_1_to_3.yaml",
    "on428_line_10_worksheet_lines_4_to_7.yaml",
    "on428_line_10.yaml",
    PART_LINE_18,
)

HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-on/on428
      required: true
      exports:
        - ca-on/basic_personal_amount
        - ca-on/on428_age_amount_line_10
        - ca-on/on428_personal_amounts_subtotal_line_18
    """)


def line_18(
    take_home_service: TakeHomeService,
    salary: str,
    partner: str | None = None,
    dependant: str | None = None,
) -> Decimal:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        kind = artifact_kinds().kind("ca/eligible_dependant_net_income_line_4")
        given.append(Artifact(kind, D(dependant)))
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(
            Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1)
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-on/on428"]
    return sheet.get(ON428_PERSONAL_AMOUNTS_SUBTOTAL_LINE_18).value


@pytest.mark.parametrize("salary", ["20000", "70000"])
def test_line_18_is_line_9_alone_with_no_partner_net_income(
    take_home_service: TakeHomeService, salary: str
) -> None:
    assert line_18(take_home_service, salary) == D("12747.00")


@pytest.mark.parametrize(
    ("partner", "total"),
    [("0", "23570.00"), ("1082", "23570.00"), ("5000", "19652.00"), ("12000", "12747.00")],
)
def test_line_18_adds_the_spouse_amount_of_line_13(
    take_home_service: TakeHomeService, partner: str, total: str
) -> None:
    assert line_18(take_home_service, "70000", partner) == D(total)


@pytest.mark.parametrize(
    ("dependant", "total"),
    [("0", "23570.00"), ("5000", "19652.00"), ("12000", "12747.00")],
)
def test_line_18_adds_the_eligible_dependant_amount_of_line_16(
    take_home_service: TakeHomeService, dependant: str, total: str
) -> None:
    assert line_18(take_home_service, "70000", dependant=dependant) == D(total)
