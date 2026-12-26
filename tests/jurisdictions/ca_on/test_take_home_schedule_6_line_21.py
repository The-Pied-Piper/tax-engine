"""Schedule 6 (2025) line 21, the maximum benefit of the basic Canada workers benefit, as the
Ontario take-home manifest part wires it: the printed amount, taken whole through
core/credit_amount, times the T1's aged 19 or older flag.

Line 21: "If you had an eligible spouse or an eligible dependant, enter $2,813. If not, enter
$1,633."

The manifest part is loaded from the package. The header, the salary input and the form's export
are made up here, because the shared scaffold owns them. These tests give no spouse or parent
answer, so the figure is the printed $1,633.00 whatever the salary: no salary reaches this line.
The $2,813 branch is tested end to end in `end_to_end/test_cwb_with_spouse_or_dependant.py`.

The schedule's opening conditions (CRA 5000-S6): "Complete this schedule if you met all of the
following conditions in 2025: ... You were, at the end of the year, 19 years of age or older, or you
resided with your spouse or common-law partner or your child". The engine models a filer with no
spouse, partner or child, so a filer under 19 at the end of the year (born after 2006 for 2025) has
a maximum of $0.00; a request with no year of birth keeps the benefit.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import (
    CWB_AGE_19_OR_OLDER,
    CWB_MAXIMUM,
    CWB_MAXIMUM_CLAIM,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.federal_forms import FEDERAL_FORMS, form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import non_negative

D = Decimal

PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
    "schedule_6_line_38101_inputs.yaml",
    "schedule_6_line_38101.yaml",
    "schedule_6_partner_died_on_or_before_june_30_inputs.yaml",
    "schedule_6_partner_died_on_or_before_june_30.yaml",
    "schedule_6_eligible_spouse_conditions_inputs.yaml",
    "schedule_6_eligible_spouse_conditions.yaml",
    "schedule_6_eligible_spouse.yaml",
    "schedule_6_eligible_spouse_or_dependant.yaml",
    "schedule_6_resided_with_partner.yaml",
    "schedule_6_age_19_or_older.yaml",
    "schedule_6_line_21.yaml",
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
        - ca/cwb_maximum
    """)


def line_21(take_home_service: TakeHomeService, year: int | None = None) -> Decimal:
    given = () if year is None else (Artifact(BIRTH_YEAR, year),)
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, given)
    )
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet.get(CWB_MAXIMUM).value


@pytest.mark.parametrize("year", [None, 1955, 1980, 2006])
def test_line_21_is_the_printed_1633_when_19_or_older_or_the_year_is_left_out(
    take_home_service: TakeHomeService, year: int | None
) -> None:
    value = line_21(take_home_service, year)
    assert value == D("1633.00")
    assert value.as_tuple().exponent == -2


@pytest.mark.parametrize("year", [2007, 2008, 2020])
def test_line_21_is_zero_when_under_19_at_the_end_of_2025(
    take_home_service: TakeHomeService, year: int
) -> None:
    value = line_21(take_home_service, year)
    assert value == D("0.00")
    assert value.as_tuple().exponent == -2


def test_the_age_parts_read_the_year_and_work_out_the_age_test() -> None:
    resided_path = FEDERAL_FORMS / "schedule_6" / "schedule_6_resided_with_partner.yaml"
    age_path = FEDERAL_FORMS / "schedule_6" / "schedule_6_age_19_or_older.yaml"
    resided_part = yaml.safe_load(resided_path.read_text(encoding="utf-8"))
    age_part = yaml.safe_load(age_path.read_text(encoding="utf-8"))

    assert resided_part["form"] == age_part["form"] == {"name": "ca/schedule_6"}
    (resided,) = resided_part["capabilities"]
    year, flag = age_part["capabilities"]
    assert year["name"] == "core/first_record_count"
    assert year["consumes"] == {"records": "ca/t1_lines_copied_by_provinces.birth_year_checked"}
    assert year["produces"] == {"output": "ca/cwb_birth_year"}
    assert resided["name"] == "ca/count_by_conditions"
    assert resided["params"] == {"conditions": "ca/cwb_resided_with_partner_conditions"}
    assert resided["consumes"]["counts"] == [
        "ca/cwb_spouse_or_common_law_partner",
        "ca/cwb_partner_died_on_or_before_june_30_checked",
        "ca/cwb_partner_separate_and_apart_90_days_checked",
        "ca/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death_checked",
    ]
    assert resided["produces"] == {"output": "ca/cwb_resided_with_partner"}
    assert flag["name"] == "ca/count_by_conditions"
    assert flag["params"] == {"conditions": "ca/cwb_age_19_or_older_conditions"}
    assert flag["consumes"]["counts"] == [
        "ca/cwb_birth_year",
        "ca/cwb_resided_with_partner",
        "ca/cwb_parent_of_a_child",
    ]
    assert flag["produces"] == {"output": "ca/cwb_age_19_or_older"}


def test_the_part_claims_both_figures_chooses_one_and_multiplies_by_the_age_test() -> None:
    path = FEDERAL_FORMS / "schedule_6" / "schedule_6_line_21.yaml"
    part = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_6"}
    claim, family_claim, choice, line = part["capabilities"]
    assert claim["name"] == "core/credit_amount"
    assert claim["params"] == {"amount": "ca/cwb_maximum"}
    assert claim["produces"] == {"output": "ca/cwb_maximum_claim"}
    assert family_claim["name"] == "core/credit_amount"
    assert family_claim["params"] == {"amount": "ca/cwb_maximum_with_eligible_spouse_or_dependant"}
    assert family_claim["produces"] == {
        "output": "ca/cwb_maximum_claim_with_eligible_spouse_or_dependant"
    }
    assert choice["name"] == "core/choose_by_count"
    assert choice["consumes"] == {
        "count": "ca/cwb_eligible_spouse_or_dependant",
        "when_none": "ca/cwb_maximum_claim",
        "when_any": "ca/cwb_maximum_claim_with_eligible_spouse_or_dependant",
    }
    assert choice["produces"] == {"output": "ca/cwb_maximum_chosen"}
    assert line["name"] == "core/times_count"
    assert line["title"] == "Maximum benefit"
    assert line["reference"] == "21"
    assert line["unit"] == "ca/cad"
    assert line["consumes"] == {
        "amount": "ca/cwb_maximum_chosen",
        "count": "ca/cwb_age_19_or_older",
    }
    assert line["blank"] == {"count": "1"}
    assert line["produces"] == {"output": "ca/cwb_maximum"}


def test_the_claim_and_the_line_are_non_negative_amount_kinds_and_the_flag_a_count() -> None:
    assert non_negative(CWB_MAXIMUM_CLAIM)
    assert non_negative(CWB_MAXIMUM)
    assert non_negative(CWB_AGE_19_OR_OLDER)
    assert CWB_AGE_19_OR_OLDER.value_type is int
