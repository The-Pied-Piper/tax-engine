"""Schedule 6 (5000-S6, 2025) line 15, adjusted family net income, as the Ontario take-home manifest
parts wire it.

Form text (5000-S6 2025): "Line 15: Line 13
minus line 14 Enter this amount on line 23 and line 35. Adjusted family net income" is a
subtraction: line 13 (`ca/cwb_family_net_income_line_13`, from schedule_6_line_13.yaml) less line
14 (`ca/cwb_secondary_earner_exemption`, the optional input of schedule_6_line_14_inputs.yaml). The
take-home filer is single, with no eligible spouse, so line 14 is left out by default and read as
blank, and the line 15 part reads that blank as 0: line 15 is then line 13 alone.

The form prints no floor on line 15, so a line 14 larger than line 13 gives a negative result. The
output is the registered kind `ca/adjusted_family_net_income`, which is signed.

Line 13 is composed from the real parts, as in test_take_home_schedule_6_line_13.py: the salary is
the only required input. The manifest parts are loaded from the package. The header and the form's
export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.trace import SubtractedLine
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds, non_negative

D = Decimal
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)
ONTARIO = JurisdictionCode("CA-ON")
FORM = "ca/schedule_6"
LINE_15 = "ca/adjusted_family_net_income"
# The real parts composed beside the test's header: the salary, the real Schedule 8, and the real
# T1 taxable-income lines and inputs, so the T1 net income is read from the salary; then the line 7
# part, the line 10 part, the optional line 11 input, the line 12 part, the line 13 part this line
# subtracts from, the working income lines and the line 14 part this line subtracts, and the line 15
# part itself.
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
    "schedule_6_line_13.yaml",
    "schedule_6_line_14.yaml",
    "schedule_6_line_15.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The Schedule 6 declaration, test-local: its one export is line 15, the line under test.
SCHEDULE_6 = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - {LINE_15}
    """)


def _schedule_6(
    take_home_service: TakeHomeService, salary: str, partner: str | None = None
) -> Worksheet:
    """Schedule 6 for a salary and, if given, a partner whose working income and net income are
    both `partner`."""
    kinds = bundled_kinds()
    starting: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        starting.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
        starting.append(Artifact(kinds.kind("ca/cwb_spouse_working_income"), D(partner)))
        starting.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)))
    worksheets = take_home_service(HEADER, SCHEDULE_6, *PARTS).compute(
        TaxCalculationRequest(ONTARIO, 2025, tuple(starting))
    )
    (sheet,) = worksheets[FORM]
    return sheet


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Adjusted family net income (line 15) at salaries of $2,000 and $70,000 with no partner:
        # line 14 is 0, so each line 15 is the line 13 figure for that salary.
        ("2000", "2000.00"),
        ("70000", "69335.00"),
    ],
)
def test_schedule_6_line_15_is_line_13_when_there_is_no_secondary_earner_exemption(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = _schedule_6(take_home_service, salary)

    value = sheet.get(bundled_kinds().kind(LINE_15)).value
    assert value == D(expected)
    assert value.as_tuple().exponent == -2


def test_schedule_6_line_15_subtracts_line_14_without_a_floor(
    take_home_service: TakeHomeService,
) -> None:
    # A 20000 salary has line 12 of 19835.00 and line 5 of 20000.00, and a partner at 15000.00 has
    # both lines at 15000.00: line 13 is 34835.00, line 14 the partner's 15000.00 (the partner
    # earns less), so line 15 is 19835.00.
    sheet = _schedule_6(take_home_service, "20000", "15000.00")

    value = sheet.get(bundled_kinds().kind(LINE_15)).value
    assert value == D("19835.00")
    assert value.as_tuple().exponent == -2


def test_the_line_15_kind_is_registered_and_signed() -> None:
    # Signed: line 15 prints no "if negative" rule, so a line 14 above line 13 gives a negative
    # adjusted family net income.
    kind = bundled_kinds().kind(LINE_15)

    assert kind.identifier == LINE_15
    assert non_negative(kind) is False


def test_the_line_15_step_traces_the_cent_rounding(take_home_service: TakeHomeService) -> None:
    sheet = _schedule_6(take_home_service, "70000")

    (line,) = [
        line
        for line in sheet.trace
        if isinstance(line, SubtractedLine) and line.output.identifier == LINE_15
    ]

    assert line.rounding == CENT
    assert str(line.result) == "69335.00"
