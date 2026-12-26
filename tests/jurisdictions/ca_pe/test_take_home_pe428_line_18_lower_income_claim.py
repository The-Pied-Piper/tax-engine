"""PE428 (2025) line 18 for a filer with a spouse or common-law partner, from the real parts.

Guide 5002-PC line 58230: "If you had a spouse or common-law partner at the end of the year, only
the person with the lower net income (including zero income) can claim this amount. If you and your
spouse or common-law partner have equal net incomes, you have to decide who will claim this
amount." The filer's net income is line 68 column 1 and the partner's is the figure of line 12
(Schedule 5 line 4); the filer claims unless their net income is above the partner's, and a partner
whose net income is left out is refused when a child is listed.
One child born 10 March 2022 gives 12 months.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.errors import BlankNotAllowedError
from tests.jurisdictions.ca_pe import pe428_young_children_support as s
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import compute, value

D = Decimal
BORN = ((2022, 3, 10),)
PARTNER = "ca/spouse_net_income_line_4"
ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
LINE_68 = "ca-pe/pe428_net_income_line_68"


def test_the_claim_is_a_partner_check_then_the_conditions_of_the_lower_net_income() -> None:
    assert s.part("pe428_line_18_lower_income_claim.yaml") == {
        "form": {"name": "ca-pe/pe428"},
        "capabilities": [
            {
                "name": "core/first_record_count",
                "title": "Spouse or common-law partner on December 31",
                "consumes": {
                    "records": "ca/t1_lines_copied_by_provinces."
                    "spouse_or_common_law_partner_on_december_31_checked"
                },
                "produces": {"output": "ca-pe/pe428_spouse_or_common_law_partner_on_december_31"},
            },
            {
                "name": "ca/count_by_conditions",
                "title": "Partner's net income needed for the amount for young children",
                "params": {"conditions": "ca-pe/young_children_partner_figure_needed_conditions"},
                "consumes": {
                    "counts": ["ca-pe/pe428_spouse_or_common_law_partner_on_december_31"],
                    "amounts": ["ca-pe/pe428_young_children_months_total"],
                },
                "produces": {"output": "ca-pe/pe428_young_children_partner_figure_needed"},
            },
            {
                "name": "core/sum_not_below_zero",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {"parts": ["ca-pe/pe428_net_income_line_68"]},
                "blank": {"ca-pe/pe428_net_income_line_68": "pass_on"},
                "produces": {"output": "ca-pe/pe428_young_children_net_income_not_below_zero"},
            },
            {
                "name": "core/sum_not_below_zero",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {"parts": ["ca-pe/pe428_spouse_net_income_line_12"]},
                "blank": {"ca-pe/pe428_spouse_net_income_line_12": "pass_on"},
                "produces": {
                    "output": "ca-pe/pe428_young_children_spouse_net_income_not_below_zero"
                },
            },
            {
                "name": "core/choose_by_count",
                "title": "Net income to compare with the filer's",
                "unit": "ca/cad",
                "consumes": {
                    "count": "ca-pe/pe428_young_children_partner_figure_needed",
                    "when_none": "ca-pe/pe428_young_children_net_income_not_below_zero",
                    "when_any": "ca-pe/pe428_young_children_spouse_net_income_not_below_zero",
                },
                "blank": {"when_any": "compute"},
                "produces": {"output": "ca-pe/pe428_young_children_compared_net_income"},
            },
            {
                "name": "ca/count_by_conditions",
                "title": "Spouse or common-law partner with the lower net income may claim the "
                "amount for young children",
                "params": {"conditions": "ca-pe/young_children_lower_net_income_conditions"},
                "consumes": {
                    "counts": [],
                    "amounts": [
                        "ca-pe/pe428_young_children_net_income_not_below_zero",
                        "ca-pe/pe428_young_children_compared_net_income",
                    ],
                },
                "produces": {"output": "ca-pe/pe428_young_children_lower_income_claim"},
            },
        ],
    }


@pytest.mark.parametrize(
    ("given", "line_58229", "line_18"),
    [
        ({}, "12", "1200.00"),  # no partner
        ({PARTNER: "90000"}, "12", "1200.00"),  # no partner answer: the figure is not read
        ({ANSWER: "1", PARTNER: "90000"}, "12", "1200.00"),  # the filer's is the lower
        ({ANSWER: "1", PARTNER: "0"}, "0", "0.00"),  # the partner's zero is the lower
    ],
)
def test_only_the_lower_net_income_claims(
    take_home_service: TakeHomeService, given: dict[str, str], line_58229: str, line_18: str
) -> None:
    sheet = compute(s.service(take_home_service, s.LINE_58229), "40000", given, BORN)

    assert value(sheet, s.LINE_58229) == D(line_58229)
    assert value(sheet, s.LINE_18) == D(line_18)


# Salary 40,000 less the enhanced CPP deduction of 365.00 is a net income of 39,635.00.
@pytest.mark.parametrize(
    ("partner", "line_18"),
    [("39634.99", "0.00"), ("39635.00", "1200.00"), ("39635.01", "1200.00")],
)
def test_a_tie_claims_and_one_cent_decides_otherwise(
    take_home_service: TakeHomeService, partner: str, line_18: str
) -> None:
    service = s.service(take_home_service, LINE_68)
    assert value(compute(service, "40000"), LINE_68) == D("39635.00")

    sheet = compute(service, "40000", {ANSWER: "1", PARTNER: partner}, BORN)

    assert value(sheet, s.LINE_18) == D(line_18)


def test_a_partner_without_a_net_income_is_refused(take_home_service: TakeHomeService) -> None:
    sheet_of = s.service(take_home_service, s.LINE_18)

    with pytest.raises(BlankNotAllowedError, match="'spouse_net_income_line_4' was left blank"):
        compute(sheet_of, "40000", {ANSWER: "1"}, BORN)


def test_a_partner_loss_is_a_net_income_of_zero_so_it_ties_with_a_filer_of_zero(
    take_home_service: TakeHomeService,
) -> None:
    sheet = compute(
        s.service(take_home_service, s.LINE_18), "0", {ANSWER: "1", PARTNER: "-500"}, BORN
    )

    assert value(sheet, s.LINE_18) == D("1200.00")
