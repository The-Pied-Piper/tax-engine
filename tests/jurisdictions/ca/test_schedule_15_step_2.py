"""Schedule 15 (5000-S15, 2025) Step 2, "Calculate your annual FHSA limit for 2025", lines 1 to 40.

The form is composed by `tests/schedule_15_support.py` (no province imports it yet). Every figure
is hand-computed from the printed lines, not a CRA example. Every input is optional, a blank read as
0, so each case names only the figures it gives.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
import yaml

from tax_engine.domain.errors import InputAboveBoundError
from tests.federal_forms import FEDERAL_FORMS
from tests.schedule_15_support import line, schedule_15

D = Decimal

# year, figures given, line 40. The kind names are those of `ca/fhsa_<name>`.
CASES: list[tuple[int, dict[str, str], str]] = [
    # 8,000 contributed: line 13 is 8,000 and line 16 is the printed 8,000, so line 40 is 8,000.
    (2025, {"contributions_in_2025": "8000"}, "8000.00"),
    # Contributions of 12,000 and a carryforward of 4,000: line 13 is 12,000, line 16 is 12,000.
    (2026, {"contributions_in_2025": "12000", "carryforward_for_2025": "4000"}, "12000.00"),
    # Designated withdrawals of 2,000 with no contributions after a first qualifying withdrawal:
    # line 12 is 2,000, so line 13 is 8,000 less 2,000.
    (2025, {"contributions_in_2025": "8000", "designated_withdrawals_in_2025": "2000"}, "6000.00"),
    # A 3,000 transfer from an RRSP: line 23 is 3,000, and line 35 is 0, so line 36 is 3,000 and
    # line 39 is 8,000 less 3,000, the lesser of 8,000 (line 13) and it.
    (2025, {"contributions_in_2025": "8000", "rrsp_transfers_in_2025": "3000"}, "5000.00"),
    # Transfers of 2024 and prior years of 5,000 and of 2025 of 1,000, with variable "H" of 1,000
    # and variable "F" of 500: line 23 is 6,000, line 29 is 4,000, line 33 is 4,000 (line 32 is
    # 8,000), line 35 is 4,500, line 36 is 1,500, so line 39 is 8,000 less 1,500.
    (
        2025,
        {
            "contributions_in_2025": "8000",
            "rrsp_transfers_in_2024_and_prior_years": "5000",
            "rrsp_transfers_in_2025": "1000",
            "variable_h_amount": "1000",
            "variable_f_amount": "500",
        },
        "6500.00",
    ),
    # The maximum participation period ended in a prior year: line 40 is the printed 0.
    (2025, {"contributions_in_2025": "8000", "maximum_participation_period_ended": "1"}, "0.00"),
]
IDS = [
    "contributions",
    "carryforward-2026",
    "designated-withdrawals",
    "rrsp-transfer",
    "prior-years",
    "mpp-ended",
]


@pytest.mark.parametrize(("year", "given", "expected"), CASES, ids=IDS)
def test_line_40_is_the_annual_fhsa_limit(
    tmp_path: Path, year: int, given: dict[str, str], expected: str
) -> None:
    assert line(schedule_15(tmp_path, year, **given), "annual_limit") == D(expected)


def test_the_lines_between_are_the_printed_sums_and_differences(tmp_path: Path) -> None:
    sheet = schedule_15(
        tmp_path,
        2025,
        contributions_in_2025="9000",
        contributions_in_2025_after_first_qualifying_withdrawal="1500",
        variable_b_amount="2000",
        designated_withdrawals_in_2025="4000",
        contributions_in_2024="3000",
        contributions_in_2024_before_first_qualifying_withdrawal="2500",
        carryforward_for_2025="600",
    )

    # Line 3 is 7,500, line 5 is 9,500, line 9 is 500, line 11 is 2,000, line 12 is 2,000, line 13
    # is 7,500, line 16 is 8,600 and, with no transfers, line 39 is 8,600.
    assert line(sheet, "contributions_in_2025_before_first_qualifying_withdrawal") == D("7500.00")
    assert line(sheet, "contributions_plus_variable_b_amount") == D("9500.00")
    assert line(sheet, "contributions_in_2024_after_first_qualifying_withdrawal") == D("500.00")
    assert line(sheet, "contributions_after_first_qualifying_withdrawal") == D("2000.00")
    assert line(sheet, "excess_designated_withdrawals") == D("2000.00")
    assert line(sheet, "contributions_limit") == D("7500.00")
    assert line(sheet, "annual_amount_with_carryforward") == D("8600.00")
    assert line(sheet, "annual_amount_after_transfers") == D("8600.00")
    assert line(sheet, "annual_limit") == D("7500.00")


@pytest.mark.parametrize(
    "given",
    [
        {
            "contributions_in_2025": "1000",
            "contributions_in_2025_after_first_qualifying_withdrawal": "1001",
        },
        {
            "contributions_in_2024": "1000",
            "contributions_in_2024_before_first_qualifying_withdrawal": "1001",
        },
        {"maximum_participation_period_ended": "2"},
    ],
    ids=["line-2-above-line-1", "line-8-above-line-7", "mpp-answer-above-1"],
)
def test_an_answer_that_cannot_be_larger_is_refused_not_capped(
    tmp_path: Path, given: dict[str, str]
) -> None:
    with pytest.raises(InputAboveBoundError):
        schedule_15(tmp_path, 2025, **given)


def test_every_amount_the_form_declares_is_in_dollars() -> None:
    # No return imports the form yet, so the manifest-wide units test does not read it.
    for path in sorted((FEDERAL_FORMS / "schedule_15").glob("*.yaml")):
        body = yaml.safe_load(path.read_text(encoding="utf-8"))
        for declared in [*(body.get("inputs") or []), *(body.get("capabilities") or [])]:
            counts = declared["name"] in (
                "ca/fhsa_maximum_participation_period_ended",
                "ca/yes_or_no_count",
            )
            assert declared.get("unit") == (None if counts else "ca/cad"), (path.name, declared)
