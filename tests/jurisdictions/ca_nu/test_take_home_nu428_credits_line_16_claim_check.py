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
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.conditions import CONDITIONS
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import value
from tests.jurisdictions.ca_nu.test_take_home_nu428_credits_line_19 import (
    DEPENDANT_NET_INCOME,
    IDENTIFIER,
    PARTNER_NET_INCOME,
    PARTS,
    SPOUSE,
    _sheet,
)

D = Decimal
PART = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)


def test_the_part_is_the_three_steps_of_the_schedule_5_check_on_lines_13_and_16() -> None:
    part: dict[str, Any] = yaml.safe_load(
        (PART / "nu428_credits_line_16_claim_check.yaml").read_text(encoding="utf-8")
    )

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


@pytest.mark.parametrize("partner", ["17000", "19273.99", "0"])
def test_a_partner_amount_and_a_dependant_amount_together_are_refused(
    take_home_service: TakeHomeService, partner: str
) -> None:
    given = {PARTNER_NET_INCOME: partner, SPOUSE: "1", DEPENDANT_NET_INCOME: "5000"}

    with pytest.raises(InputBelowBoundError):
        _sheet(take_home_service, "20000", given)


def test_a_dependant_net_income_in_the_band_with_a_partner_amount_is_refused(
    take_home_service: TakeHomeService,
) -> None:
    given = {PARTNER_NET_INCOME: "5000", SPOUSE: "1", DEPENDANT_NET_INCOME: "17000"}

    with pytest.raises(InputBelowBoundError):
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


def test_the_part_is_one_of_the_parts_line_19_needs() -> None:
    assert "nu428_credits_line_16_claim_check.yaml" in PARTS


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_condition_and_the_minimum_are_the_schedule_5_ones_on_lines_13_and_16(
    year: int,
) -> None:
    conditions = SOURCE.get("ca-nu/eligible_dependant_claim_conditions", year, CONDITIONS)
    minimum = SOURCE.get("ca-nu/eligible_dependant_claim_allowed_minimum", year, AMOUNT)

    assert conditions.values.count_when_any_applies == 0
    assert [
        [test.position for part in condition.parts for test in part.tests]
        for condition in conditions.values.conditions
    ] == [[1, 2]]
    assert minimum.values == Amount(D("1"))
