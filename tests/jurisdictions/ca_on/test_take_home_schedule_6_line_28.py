"""Schedule 6 (5000-S6, 2025) line 28, the Canada workers benefit to T1 line 45300, as the Ontario
take-home manifest parts wire it.

Form text (5000-S6 2025): "Line 28: Line 22
minus line 27 (if negative, enter "0") If you are not completing Step 3, enter this amount on line
45300 of your return." Line 22 is the basic benefit before reduction
(`ca/cwb_basic_benefit_line_22`, from schedule_6_line_22.yaml) and line 27 is the reduction amount
(`ca/cwb_reduction_line_27`, from schedule_6_line_27.yaml). Line 28 is one
core/subtract_not_below_zero of line 27 from line 22, so the result is floored at zero. The
take-home filer does not complete Step 3 (no disability tax credit), so line 28 is the figure that
goes to T1 line 45300.

The test loads the parts of test_take_home_schedule_6_line_27.py, then the line 1, 5, 6, 17, 18,
20, 21 and 22 parts that line 22 needs, and the line 24 and 25 parts that line 27 needs, then the
line 28 part under test. The manifest parts are loaded from the package. The header and the form's
export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import CWB_BENEFIT_LINE_28
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME, OTHER_EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds

D = Decimal
# The parts of test_take_home_schedule_6_line_27.py, with the line 1, 5, 6, 17, 18, 20, 21 and 22
# parts that line 22 reads inserted in form order, then the line 28 part under test.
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
    "schedule_6_filer_conditions_inputs.yaml",
    "schedule_6_filer_conditions.yaml",
    "schedule_6_filer_conditions_met.yaml",
    "schedule_6_eligible_spouse.yaml",
    "schedule_6_line_6.yaml",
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
    "schedule_6_line_17.yaml",
    "schedule_6_line_18.yaml",
    "schedule_6_line_20.yaml",
    "schedule_6_line_38100_inputs.yaml",
    "schedule_6_line_38100.yaml",
    "schedule_6_eligible_dependant_conditions_inputs.yaml",
    "schedule_6_eligible_dependant_conditions.yaml",
    "schedule_6_eligible_dependant.yaml",
    "schedule_6_eligible_spouse_or_dependant.yaml",
    "schedule_6_resided_with_partner.yaml",
    "schedule_6_resided_with_child_inputs.yaml",
    "schedule_6_resided_with_child.yaml",
    "schedule_6_age_19_or_older.yaml",
    "schedule_6_line_21.yaml",
    "schedule_6_line_22.yaml",
    "schedule_6_line_24.yaml",
    "schedule_6_line_25.yaml",
    "schedule_6_line_26.yaml",
    "schedule_6_line_27.yaml",
    "schedule_6_line_28.yaml",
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
      name: ca/schedule_6
      required: true
      exports:
        - ca/cwb_benefit_line_28
    """)


def line_28(
    take_home_service: TakeHomeService,
    salary: str,
    other: str | None = None,
    year: int | None = None,
    failed_condition: str | None = None,
) -> Decimal:
    artifacts: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if other is not None:
        artifacts.append(Artifact(OTHER_EMPLOYMENT_INCOME, D(other)))
    if year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, year))
    if failed_condition is not None:
        artifacts.append(Artifact(bundled_kinds().kind(failed_condition), 1))
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(artifacts))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet.get(CWB_BENEFIT_LINE_28).value


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 22 is $1,633.00 and line 27 is $432.00, so line 28 is $1,201.00.
        ("30000", "1201.00"),
        # Line 22 is $1,633.00 and line 27 is $1,917.00, which is more than line 22. The difference
        # is -$284.00, floored at zero, so line 28 is $0.00.
        ("40000", "0.00"),
    ],
)
def test_schedule_6_line_28_is_line_22_minus_line_27_not_below_zero(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    value = line_28(take_home_service, salary)
    assert value == D(expected)
    assert value.as_tuple().exponent == -2


@pytest.mark.parametrize("salary", ["40000", "70000"])
def test_schedule_6_line_28_is_zero_when_line_27_exceeds_line_22(
    take_home_service: TakeHomeService, salary: str
) -> None:
    # Line 27 (the reduction) is more than line 22 (the basic benefit) at these salaries, so the
    # subtraction is negative and the form's "(if negative, enter "0")" makes line 28 zero, not a
    # negative amount on T1 line 45300.
    value = line_28(take_home_service, salary)
    assert value == D("0.00")
    assert value.as_tuple().exponent == -2


def test_schedule_6_line_28_counts_other_employment_income(
    take_home_service: TakeHomeService,
) -> None:
    # $20,000 salary and $10,000 other employment income (line 10400): line 1 is $30,000.00, so
    # working income is $30,000.00 and net income is $29,835.00. Line 22 is $1,633.00 and line 27
    # is $447.00 (15% of the $2,980.00 over $26,855.00), so line 28 is $1,186.00. Salary alone
    # leaves line 28 at $1,633.00.
    value = line_28(take_home_service, "20000", "10000")
    assert value == D("1186.00")
    assert value.as_tuple().exponent == -2


@pytest.mark.parametrize("year", [2007, 2008])
def test_schedule_6_line_28_is_zero_for_a_filer_under_19_at_the_end_of_2025(
    take_home_service: TakeHomeService, year: int
) -> None:
    # Born 2007 or 2008 the filer is 18 or 17 on 31 December 2025, so line 21 is $0.00, line 22 is
    # $0.00 and line 28 is $0.00 though the same salary gives $1,201.00 at 19 or older.
    assert line_28(take_home_service, "30000", year=year) == D("0.00")


@pytest.mark.parametrize(
    "condition",
    [
        "ca/cwb_filer_not_resident_throughout_year",
        "ca/cwb_filer_full_time_student_without_eligible_dependant",
        "ca/cwb_filer_confined_90_days",
        "ca/cwb_filer_exempt_from_income_tax",
        "ca/cwb_filer_died_on_or_before_june_30",
    ],
)
def test_schedule_6_line_28_is_zero_for_a_filer_who_fails_a_printed_condition(
    take_home_service: TakeHomeService, condition: str
) -> None:
    # The same $30,000 salary gives $1,201.00 above; a yes to any one of the filer's own conditions
    # means the filer cannot claim the benefit, so line 28 is $0.00.
    value = line_28(take_home_service, "30000", failed_condition=condition)
    assert value == D("0.00")
    assert value.as_tuple().exponent == -2
