"""NU428 (2025) line 16 beside line 13: the dependant amount is not claimed with the spouse amount.

Guide 5014-PC (line 58160): the amount is claimed "if the rules are met for claiming the amount on
line 30400 of your return", which Schedule 5 allows only when no amount was claimed on line 30300,
the spouse amount of line 13 (line 58120). Schedule 5 compares only the federal amounts, both 0 for
a partner whose net income is between the federal base and 19,274.00, so this form's own two lines
are compared. Built as `ca/schedule_5_line_30400_claim_check` is.

Hand-computed on the printed base of 19,274.00 for both lines: a partner net income of 17,000.00
gives line 13 of 2,274.00; of 19,274.00 or more gives 0.00. A dependant net income of 5,000.00 gives
line 16 of 14,274.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.domain.errors import InputBelowBoundError
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_nu.test_take_home_nu428_credits_line_18_chart import _part

D = Decimal
IDENTIFIER = "ca-nu/nu428_credits_subtotal_line_19"
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
DEPENDANT_NET_INCOME = "ca/eligible_dependant_net_income_line_4"
LIVED_WITH = "ca/partner_lived_with_supported_or_supported_by"
PARTS = (
    *FEDERAL_PARTS,
    "nu428_credits_line_9.yaml",
    "nu428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nu428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nu428_credits_line_10.yaml",
    "nu428_credits_line_11.yaml",
    "nu428_credits_line_12.yaml",
    "nu428_credits_line_13.yaml",
    "nu428_credits_eligible_dependant.yaml",
    "nu428_credits_line_14.yaml",
    "nu428_credits_line_15.yaml",
    "nu428_credits_line_16.yaml",
    "nu428_credits_line_16_copy.yaml",
    "nu428_credits_line_16_claim_check.yaml",
    "nu428_credits_line_17_input.yaml",
    *CHART_PARTS,
    "nu428_credits_line_19.yaml",
)


def _sheet(take_home_service: TakeHomeService, salary: str, given: dict[str, str]) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    if PARTNER_NET_INCOME in given and DEPENDANT_NET_INCOME in given:
        # Schedule 5 refuses a dependant beside a partner lived with; these cases are the partner
        # not lived with, so only the territorial check is under test.
        given = {**given, LIVED_WITH: "0"}
    return compute(service, salary, given)


def test_the_part_is_the_three_steps_of_the_schedule_5_check_on_lines_13_and_16() -> None:
    part = _part("nu428_credits_line_16_claim_check.yaml")

    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    assert part["capabilities"] == [
        {
            "name": "ca/count_by_conditions",
            "title": "Whether line 16 may be claimed beside line 13",
            "params": {"conditions": "ca-nu/eligible_dependant_claim_conditions"},
            "consumes": {
                "counts": [],
                "amounts": [
                    "ca-nu/nu428_spouse_or_common_law_partner_amount_line_13",
                    "ca-nu/nu428_eligible_dependant_amount_copied_line_16",
                ],
            },
            "blank": {"amounts": "0"},
            "produces": {"output": "ca-nu/nu428_eligible_dependant_claim_allowed"},
        },
        {
            "name": "core/count_at_least_figure",
            "title": "Line 16 may be claimed beside line 13",
            "params": {"minimum": "ca-nu/eligible_dependant_claim_allowed_minimum"},
            "consumes": {"count": "ca-nu/nu428_eligible_dependant_claim_allowed"},
            "produces": {"output": "ca-nu/nu428_eligible_dependant_claim_allowed_checked"},
        },
        {
            "name": "core/times_count",
            "title": "Amount for an eligible dependant allowed",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_eligible_dependant_amount_copied_line_16",
                "count": "ca-nu/nu428_eligible_dependant_claim_allowed_checked",
            },
            "blank": {"amount": "pass_on"},
            "produces": {"output": "ca-nu/nu428_eligible_dependant_amount_allowed"},
        },
    ]


# The partner's net income is above the federal base (no federal spouse amount) and below 19,274.
@pytest.mark.parametrize("partner", ["17000", "19273.99"])
def test_a_partner_amount_and_a_dependant_amount_together_are_refused(
    take_home_service: TakeHomeService, partner: str
) -> None:
    given = {PARTNER_NET_INCOME: partner, SPOUSE: "1", DEPENDANT_NET_INCOME: "5000"}

    with pytest.raises(InputBelowBoundError, match="nu428_eligible_dependant_claim_allowed"):
        _sheet(take_home_service, "20000", given)


@pytest.mark.parametrize("dependant", ["17000", "-100"])  # a negative figure is read as 0
def test_a_dependant_net_income_in_the_band_with_a_partner_amount_is_refused(
    take_home_service: TakeHomeService, dependant: str
) -> None:
    given = {PARTNER_NET_INCOME: "17000", SPOUSE: "1", DEPENDANT_NET_INCOME: dependant}

    with pytest.raises(InputBelowBoundError, match="nu428_eligible_dependant_claim_allowed"):
        _sheet(take_home_service, "20000", given)


@pytest.mark.parametrize(
    ("partner", "dependant", "total"),
    [
        ("19274", "5000", "33548.00"),  # line 13 is 0.00: only the dependant amount is claimed
        ("30000", "17000", "21548.00"),  # likewise with the dependant's net income in the band
        ("17000", None, "21548.00"),  # the spouse amount alone
        (None, "5000", "33548.00"),  # the dependant amount alone
        (None, None, "19274.00"),
    ],
)
def test_one_of_the_two_amounts_or_neither_is_credited(
    take_home_service: TakeHomeService, partner: str | None, dependant: str | None, total: str
) -> None:
    given: dict[str, str] = {}
    if partner is not None:
        given |= {PARTNER_NET_INCOME: partner, SPOUSE: "1"}
    if dependant is not None:
        given[DEPENDANT_NET_INCOME] = dependant

    assert value(_sheet(take_home_service, "20000", given), IDENTIFIER) == D(total)
