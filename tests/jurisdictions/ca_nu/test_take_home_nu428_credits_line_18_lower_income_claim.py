"""NU428 (2025) line 18 for a filer with a spouse or common-law partner, from the real parts.

Guide 5014-PC line 58230: "If you have a spouse or common-law partner, only one of you can claim
this amount. When both of you are eligible to make this claim, the person with the lower net income
must make the initial claim." The filer's net income is line 23600 before its floor and the
partner's is the figure of line 12 (Schedule 5 line 4); the filer claims unless their net income is
above the partner's, and a partner whose net income is left out is refused
when a child is listed. One child born 10 March 2022 is one child on line 63710.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.errors import BlankNotAllowedError
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    DEPENDANT_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_nu.test_take_home_nu428_credits_line_18_chart import _part

D = Decimal
BORN = ((2022, 3, 10),)
PARTNER = "ca/spouse_net_income_line_4"
ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
LINE_18 = "ca-nu/nu428_young_children_amount_line_18"
LINE_63710 = "ca-nu/nu428_young_children_number_line_63710"
NET_INCOME = "ca-nu/nu428_net_income_signed"


def _service(take_home_service: TakeHomeService) -> TaxComputationService:
    return take_home_service(
        HEADER,
        form(LINE_63710, LINE_18, NET_INCOME),
        *FEDERAL_PARTS,
        *DEPENDANT_PARTS,
        *CHART_PARTS,
    )


def test_the_claim_is_a_partner_check_a_net_income_then_the_conditions_of_the_lower() -> None:
    assert _part("nu428_credits_line_18_lower_income_claim.yaml") == {
        "form": {"name": "ca-nu/nu428_credits"},
        "capabilities": [
            {
                "name": "core/first_record_count",
                "title": "Spouse or common-law partner on December 31",
                "consumes": {
                    "records": "ca/t1_lines_copied_by_provinces."
                    "spouse_or_common_law_partner_on_december_31_checked"
                },
                "produces": {"output": "ca-nu/nu428_spouse_or_common_law_partner_on_december_31"},
            },
            {
                "name": "core/record_total",
                "title": "Net income from line 23600 of the return, before any floor",
                "unit": "ca/cad",
                "consumes": {"records": "ca/t1_taxable_income.net_income_signed"},
                "produces": {"output": NET_INCOME},
            },
            {
                "name": "ca/count_by_conditions",
                "title": "Partner's net income needed for the amount for young children",
                "params": {"conditions": "ca-nu/young_children_partner_figure_needed_conditions"},
                "consumes": {
                    "counts": ["ca-nu/nu428_spouse_or_common_law_partner_on_december_31"],
                    "amounts": ["ca-nu/nu428_young_children_number_total"],
                },
                "produces": {"output": "ca-nu/nu428_young_children_partner_figure_needed"},
            },
            {
                "name": "core/sum_not_below_zero",
                "unit": "ca/cad",
                "params": {"rounding": "ca-nu/cent_rounding"},
                "consumes": {"parts": ["ca-nu/nu428_net_income_signed"]},
                "blank": {"ca-nu/nu428_net_income_signed": "pass_on"},
                "produces": {"output": "ca-nu/nu428_young_children_net_income_not_below_zero"},
            },
            {
                "name": "core/sum_not_below_zero",
                "unit": "ca/cad",
                "params": {"rounding": "ca-nu/cent_rounding"},
                "consumes": {"parts": ["ca-nu/nu428_spouse_net_income_line_12"]},
                "blank": {"ca-nu/nu428_spouse_net_income_line_12": "pass_on"},
                "produces": {
                    "output": "ca-nu/nu428_young_children_spouse_net_income_not_below_zero"
                },
            },
            {
                "name": "core/choose_by_count",
                "title": "Net income to compare with the filer's",
                "unit": "ca/cad",
                "consumes": {
                    "count": "ca-nu/nu428_young_children_partner_figure_needed",
                    "when_none": "ca-nu/nu428_young_children_net_income_not_below_zero",
                    "when_any": "ca-nu/nu428_young_children_spouse_net_income_not_below_zero",
                },
                "blank": {"when_any": "compute"},
                "produces": {"output": "ca-nu/nu428_young_children_compared_net_income"},
            },
            {
                "name": "ca/count_by_conditions",
                "title": "Spouse or common-law partner with the lower net income may claim the "
                "amount for young children",
                "params": {"conditions": "ca-nu/young_children_lower_net_income_conditions"},
                "consumes": {
                    "counts": [],
                    "amounts": [
                        "ca-nu/nu428_young_children_net_income_not_below_zero",
                        "ca-nu/nu428_young_children_compared_net_income",
                    ],
                },
                "produces": {"output": "ca-nu/nu428_young_children_lower_income_claim"},
            },
        ],
    }


@pytest.mark.parametrize(
    ("given", "line_63710", "line_18"),
    [
        ({}, "1", "1200.00"),  # no partner
        ({PARTNER: "90000"}, "1", "1200.00"),  # no partner answer: the figure is not read
        ({ANSWER: "1", PARTNER: "90000"}, "1", "1200.00"),  # the filer's is the lower
        ({ANSWER: "1", PARTNER: "0"}, "0", "0.00"),  # the partner's zero is the lower
    ],
)
def test_only_the_lower_net_income_claims(
    take_home_service: TakeHomeService, given: dict[str, str], line_63710: str, line_18: str
) -> None:
    sheet = compute(_service(take_home_service), "40000", given, BORN)

    assert value(sheet, LINE_63710) == D(line_63710)
    assert value(sheet, LINE_18) == D(line_18)


# Salary 40,000 less the enhanced CPP deduction of 365.00 is a net income of 39,635.00.
@pytest.mark.parametrize(
    ("partner", "line_18"),
    [("39634.99", "0.00"), ("39635.00", "1200.00"), ("39635.01", "1200.00")],
)
def test_a_tie_claims_and_one_cent_decides_otherwise(
    take_home_service: TakeHomeService, partner: str, line_18: str
) -> None:
    service = _service(take_home_service)
    assert value(compute(service, "40000"), NET_INCOME) == D("39635.00")

    sheet = compute(service, "40000", {ANSWER: "1", PARTNER: partner}, BORN)

    assert value(sheet, LINE_18) == D(line_18)


def test_a_partner_without_a_net_income_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(BlankNotAllowedError, match="'spouse_net_income_line_4' was left blank"):
        compute(_service(take_home_service), "40000", {ANSWER: "1"}, BORN)


def test_a_partner_loss_is_a_net_income_of_zero_so_it_ties_with_a_filer_of_zero(
    take_home_service: TakeHomeService,
) -> None:
    sheet = compute(_service(take_home_service), "0", {ANSWER: "1", PARTNER: "-500"}, BORN)

    assert value(sheet, LINE_18) == D("1200.00")
