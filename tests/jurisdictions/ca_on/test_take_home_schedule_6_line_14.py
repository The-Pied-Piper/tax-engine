"""Schedule 6 (5000-S6, 2025) line 14, the secondary earner exemption, as the Ontario take-home
manifest parts wire it.

Form text (CRA 5000-S6-25E): "Line 14: If your working income (line 5) is less than your eligible
spouse's working income, enter whichever is less from column 1: amount from line 5 or line 12. If
your working income (line 5) is equal to or more than your eligible spouse's working income, enter
whichever is less from column 2: amount from line 5 or line 12. (maximum $16,386)".

The real parts are composed beside a test header; the salary is the filer's, and the partner's
working income and net income are the optional inputs. Hand-computed: a salary of $20,000 has line 5
of 20,000.00 and line 12 of 19,835.00; a salary of $15,000 has line 12 of 14,885.00.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds

D = Decimal
FORM = "ca/schedule_6"
LINE_14 = "ca/cwb_secondary_earner_exemption"
PARTS = (
    *form_part_names("schedule_8"),
    *form_part_names("t1_taxable_income", "t1_employment_income"),
    *form_part_names("schedule_5"),
    "schedule_6_line_1.yaml",
    "schedule_6_line_5.yaml",
    "schedule_6_line_5_column_2_inputs.yaml",
    "schedule_6_line_5_column_2.yaml",
    "schedule_6_line_38101_inputs.yaml",
    "schedule_6_line_38101.yaml",
    "schedule_6_partner_died_on_or_before_june_30_inputs.yaml",
    "schedule_6_partner_died_on_or_before_june_30.yaml",
    "schedule_6_eligible_spouse_conditions_inputs.yaml",
    "schedule_6_eligible_spouse_conditions.yaml",
    "schedule_6_line_38100_inputs.yaml",
    "schedule_6_line_38100.yaml",
    "schedule_6_eligible_dependant_conditions_inputs.yaml",
    "schedule_6_eligible_dependant_conditions.yaml",
    "schedule_6_eligible_dependant.yaml",
    "schedule_6_eligible_spouse.yaml",
    "schedule_6_line_7.yaml",
    "schedule_6_line_9.yaml",
    "schedule_6_line_10.yaml",
    "schedule_6_line_11.yaml",
    "schedule_6_line_12.yaml",
    "schedule_6_line_8_column_2_inputs.yaml",
    "schedule_6_line_8_column_2.yaml",
    "schedule_6_line_9_column_2_inputs.yaml",
    "schedule_6_line_9_column_2.yaml",
    "schedule_6_line_11_column_2_inputs.yaml",
    "schedule_6_line_11_column_2.yaml",
    "schedule_6_line_7_column_2.yaml",
    "schedule_6_line_10_column_2.yaml",
    "schedule_6_line_12_column_2.yaml",
    "schedule_6_line_14.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
SCHEDULE_6 = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - {LINE_14}
    """)


def _line_14(
    take_home_service: TakeHomeService,
    salary: str,
    working: str | None,
    net: str | None,
    spouse: int = 1,
    line_38101: int | None = None,
) -> Decimal:
    kinds = bundled_kinds()
    starting = [
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), spouse),
    ]
    if line_38101 is not None:
        starting.append(Artifact(kinds.kind("ca/cwb_eligible_spouse_line_38101"), line_38101))
    if working is not None:
        starting.append(Artifact(kinds.kind("ca/cwb_spouse_working_income"), D(working)))
    if net is not None:
        starting.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(net)))
    worksheets = take_home_service(HEADER, SCHEDULE_6, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(starting))
    )
    (sheet,) = worksheets[FORM]
    value: Decimal = sheet.get(kinds.kind(LINE_14)).value
    return value


@pytest.mark.parametrize(
    ("salary", "working", "net", "expected"),
    [
        # No partner working income: it is 0, so column 2 is 0 (the net income is given as 0).
        ("20000", None, "0", "0.00"),
        # You earn more: the lesser of the partner's line 5 and line 12 (column 2).
        ("20000", "15000", "14000", "14000.00"),
        # The partner earns more: the lesser of your line 5 and line 12 (column 1), 14,885.00.
        ("15000", "20000", "19000", "14885.00"),
        # Equal working income takes column 2.
        ("20000", "20000", "16000", "16000.00"),
        # The printed maximum of 16,386 holds the exemption.
        ("70000", "30000", "29000", "16386.00"),
        # A partner net income with no working income gives no exemption.
        ("20000", None, "10000", "0.00"),
    ],
)
def test_line_14_follows_the_higher_earner_and_the_maximum(
    take_home_service: TakeHomeService,
    salary: str,
    working: str | None,
    net: str | None,
    expected: str,
) -> None:
    value = _line_14(take_home_service, salary, working, net)

    assert value == D(expected)
    assert value.as_tuple().exponent == -2


def test_line_14_is_0_without_an_eligible_spouse(take_home_service: TakeHomeService) -> None:
    # Column 2 is completed only with an eligible spouse, so a "no" answer ignores the partner's
    # figures even when they are given.
    assert _line_14(take_home_service, "20000", "15000", "14000", spouse=0) == D("0.00")


@pytest.mark.parametrize(("line_38101", "expected"), [(0, "0.00"), (1, "14000.00")])
def test_line_14_follows_the_eligible_spouse_answer_of_line_38101(
    take_home_service: TakeHomeService, line_38101: int, expected: str
) -> None:
    # A spouse who fails the form's eligible spouse tests is answered "no" on line 38101, so
    # column 2 is left out even with a spouse answer of yes and the partner's figures given.
    value = _line_14(take_home_service, "20000", "15000", "14000", spouse=1, line_38101=line_38101)

    assert value == D(expected)
