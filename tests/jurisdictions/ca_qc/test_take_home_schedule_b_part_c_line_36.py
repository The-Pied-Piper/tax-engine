"""Quebec Schedule B (TP-1.D.B-V, 2025-12) Part C line 36, "Medical expenses (see line 381 in the
guide)", as the Quebec take-home manifest wires it. Form text: guide TP-1.G-V (2025-12), page 50,
line 381: "you can enter any part of your or your spouse's medical expenses that is more than 3% of
your income (line 275)" and the eligible expenses include "the premium payable under the Québec
prescription drug insurance plan for 2025 ... Complete Schedule K to determine the amount of your
premium"; page 62, line 447: "The maximum premium for 2025 is $755 (per spouse, in the case of a
couple)".

One `core/sum` of the typed expenses (an optional input, excluding the premium; a blank is 0), the
filer's own premium (Schedule K line 90, read through `core/record_total`) and the spouse's premium
payable (Schedule K, zero with no spouse on December 31, read through `core/record_total`). The
spouse's premium counts whether or not the filer chooses to pay it on Schedule K line 97. The chain
runs the real Schedule B and Schedule K parts (see `schedule_b_part_c_support.py`). At $20,000
Schedule K line 90 is 0.00; at $70,000 (a single filer, no group plan, no month checked) it is
755.00, the printed maximum. With a partner whose line 275 is 10,000.00 Schedule K lines 93 and 96
give a spouse's premium of 755.00 as well (Schedule K line 83 is at its 766.00 maximum, line 96 is
755.00). The expected figures are hand-computed from the printed lines, not an official example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_B_LINE_36
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import (
    FORM,
    LINE_36,
    LINE_36_PARTS,
    LINE_36_TYPED,
    SPOUSE_PREMIUM,
)
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import group_plan_all_year
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_credits_support import chain_sheet

D = Decimal
PART = "schedule_b_part_c_line_36.yaml"
EXPORTS = (LINE_36,)


def _typed(amount: str) -> Artifact[Any]:
    return Artifact(quebec_kinds().kind(LINE_36_TYPED), D(amount))


def _partner(line_275: str) -> tuple[Artifact[Any], ...]:
    kinds = artifact_kinds()
    return (
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(line_275)),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D(line_275)),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
    )


def _line_36(take_home_service: TakeHomeService, salary: str, *given: Artifact[Any]) -> str:
    sheet = chain_sheet(take_home_service, salary, EXPORTS, LINE_36_PARTS, *given, name=FORM)
    return str(sheet.get(quebec_kinds().kind(LINE_36)).value)


def test_line_36_with_no_expenses_and_no_premium_is_zero(
    take_home_service: TakeHomeService,
) -> None:
    assert _line_36(take_home_service, "20000") == "0.00"


def test_line_36_is_the_typed_expenses_alone_when_no_premium_is_payable(
    take_home_service: TakeHomeService,
) -> None:
    assert _line_36(take_home_service, "20000", _typed("1000.25")) == "1000.25"


def test_line_36_is_the_filers_own_premium_when_nothing_is_typed(
    take_home_service: TakeHomeService,
) -> None:
    assert _line_36(take_home_service, "70000") == "755.00"


def test_line_36_adds_typed_expenses_and_both_spouses_premiums_without_a_choice_to_pay(
    take_home_service: TakeHomeService,
) -> None:
    # 3,000.50 typed + 755.00 (line 90) + 755.00 (the spouse's premium payable); the answer "If you
    # wish to pay your spouse's premium" is left at its default, no.
    given = (_typed("3000.50"), *_partner("10000"))

    assert _line_36(take_home_service, "70000", *given) == "4510.50"


def test_line_36_counts_the_spouse_premium_once_when_the_filer_chooses_to_pay_it(
    take_home_service: TakeHomeService,
) -> None:
    # The answer "If you wish to pay your spouse's premium" is yes: line 97 is 755.00 as well, but
    # line 36 adds the spouse's premium payable once, the same 4,510.50 as without the choice.
    pays = Artifact(quebec_kinds().kind("ca-qc/schedule_k_pays_spouse_premium"), 1)
    given = (_typed("3000.50"), *_partner("10000"), pays)

    assert _line_36(take_home_service, "70000", *given) == "4510.50"


def test_line_36_is_the_spouse_premium_alone_when_the_filer_has_a_group_plan_all_year(
    take_home_service: TakeHomeService,
) -> None:
    # Own group plan for 12 months: line 90 is 0.00; the spouse's premium payable is still 755.00.
    given = (*_partner("10000"), *group_plan_all_year())

    assert _line_36(take_home_service, "70000", *given) == "755.00"


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_two_record_totals_and_one_sum_with_the_typed_blank_read_as_zero() -> None:
    part = _part()
    own = "ca-qc/schedule_b_own_premium_line_36"
    spouse = "ca-qc/schedule_b_spouse_premium_line_36"

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Your premium under the Québec prescription drug insurance plan",
            "unit": "ca/cad",
            "consumes": {"records": "ca-qc/tp1_schedule_k.schedule_k_premium_line_90"},
            "produces": {"output": own},
        },
        {
            "name": "core/record_total",
            "title": "Your spouse's premium under the Québec prescription drug insurance plan",
            "unit": "ca/cad",
            "consumes": {"records": f"ca-qc/tp1_schedule_k.{SPOUSE_PREMIUM.split('/')[1]}"},
            "produces": {"output": spouse},
        },
        {
            "name": "core/sum",
            "title": "Medical expenses (see line 381 in the guide)",
            "reference": "36",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {"parts": [LINE_36_TYPED, own, spouse]},
            "blank": {LINE_36_TYPED: "0"},
            "produces": {"output": LINE_36},
        },
    ]


@pytest.mark.parametrize(
    "identifier",
    [
        LINE_36,
        "ca-qc/schedule_b_own_premium_line_36",
        "ca-qc/schedule_b_spouse_premium_line_36",
    ],
)
def test_the_kinds_are_registered_non_negative_amounts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert kind.non_negative
    if identifier == LINE_36:
        assert kind is SCHEDULE_B_LINE_36
