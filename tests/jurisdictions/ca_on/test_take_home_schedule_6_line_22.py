"""Schedule 6 (5000-S6, 2025) line 22, the basic Canada workers benefit before reduction, as the
Ontario take-home manifest parts wire it.

Form text (5000-S6 2025): "Line 22: Enter whichever
is less: amount from line 20 or line 21." Line 20 is the working income rate amount, 27% of line 18
(`ca/cwb_working_income_rate_line_20`, from schedule_6_line_20.yaml). Line 21 is the printed $1,633
maximum for a filer with no eligible spouse and no eligible dependant (`ca/cwb_maximum`, from
schedule_6_line_21.yaml). Line 22 is one core/lesser_of of the two, in form order, so a tie keeps
line 20.

The test loads the line 1, 5, 6, 17, 18, 20, 21 and 22 parts: line 1 reads the salary, line 5 reads
line 1, line 6 reads line 5, line 17 prints $3,000.00, line 18 reads lines 6 and 17, line 20 reads
line 18, line 21 prints $1,633.00, and line 22 reads lines 20 and 21.

The manifest parts are loaded from the package. The header and the form's export are made up here,
because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import CWB_BASIC_BENEFIT_LINE_22
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
# The real T1 taxable-income parts (with the Schedule 8 parts its line 23300 reads), composed beside
# the form under test, which imports T1 lines 10100 and 10400 from the T1.
T1_PARTS = (
    *form_part_names("schedule_8"),
    *form_part_names("t1_taxable_income", "t1_employment_income"),
)
LINE_1_PART = "schedule_6_line_1.yaml"
LINE_10400_PART = "t1_employment_income_line_10400_inputs.yaml"
LINE_5_PART = "schedule_6_line_5.yaml"
LINE_6_PART = "schedule_6_line_6.yaml"
LINE_5_COLUMN_2_PART = "schedule_6_line_5_column_2_inputs.yaml"
LINE_5_COLUMN_2_STEP = "schedule_6_line_5_column_2.yaml"
SPOUSE_INPUT_PART = "schedule_6_line_38101_inputs.yaml"
SPOUSE_ANSWER_PART = "schedule_6_line_38101.yaml"
SPOUSE_PART = "schedule_6_eligible_spouse.yaml"
LINE_17_PART = "schedule_6_line_17.yaml"
LINE_18_PART = "schedule_6_line_18.yaml"
LINE_20_PART = "schedule_6_line_20.yaml"
ELIGIBLE_PART = "schedule_6_eligible_spouse_or_dependant.yaml"
LINE_21_PART = "schedule_6_line_21.yaml"
LINE_22_PART = "schedule_6_line_22.yaml"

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
        - ca/cwb_basic_benefit_line_22
    """)


def line_22(take_home_service: TakeHomeService, salary: str) -> Decimal:
    worksheets = take_home_service(
        HEADER,
        FORM,
        *T1_PARTS,
        LINE_1_PART,
        LINE_5_PART,
        LINE_5_COLUMN_2_PART,
        LINE_5_COLUMN_2_STEP,
        SPOUSE_INPUT_PART,
        SPOUSE_ANSWER_PART,
        "schedule_6_partner_died_on_or_before_june_30_inputs.yaml",
        "schedule_6_partner_died_on_or_before_june_30.yaml",
        "schedule_6_eligible_spouse_conditions_inputs.yaml",
        "schedule_6_eligible_spouse_conditions.yaml",
        SPOUSE_PART,
        LINE_6_PART,
        LINE_17_PART,
        LINE_18_PART,
        LINE_20_PART,
        "schedule_6_line_38100_inputs.yaml",
        "schedule_6_line_38100.yaml",
        "schedule_6_eligible_dependant_conditions_inputs.yaml",
        "schedule_6_eligible_dependant_conditions.yaml",
        "schedule_6_eligible_dependant.yaml",
        ELIGIBLE_PART,
        "schedule_6_resided_with_partner.yaml",
        "schedule_6_resided_with_child_inputs.yaml",
        "schedule_6_resided_with_child.yaml",
        "schedule_6_age_19_or_older.yaml",
        LINE_21_PART,
        LINE_22_PART,
    ).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"), 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet.get(CWB_BASIC_BENEFIT_LINE_22).value


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 20 is $810.00, which is less than $1,633.00.
        ("6000", "810.00"),
        # Line 20 is $4,590.00, so line 21 of $1,633.00 is the lesser.
        ("20000", "1633.00"),
    ],
)
def test_schedule_6_line_22_is_the_lesser_of_line_20_and_line_21(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    value = line_22(take_home_service, salary)
    assert value == D(expected)
    assert value.as_tuple().exponent == -2


def test_schedule_6_line_22_takes_line_21_when_line_20_rounds_to_it(
    take_home_service: TakeHomeService,
) -> None:
    # Line 18 is $6,048.15 (line 6 of $9,048.15 less line 17 of $3,000.00). Line 20 is 27% of it,
    # $1,633.0005, which rounds half-up to $1,633.00. That equals line 21, so the result is
    # $1,633.00 whichever of the two is listed first.
    value = line_22(take_home_service, "9048.15")
    assert value == D("1633.00")
    assert value.as_tuple().exponent == -2
