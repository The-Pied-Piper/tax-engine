"""Schedule 15 (5000-S15, 2025) Step 3, "Calculate your FHSA deduction", lines 41 to 57.

The form is composed by `tests/schedule_15_support.py` (no province imports it yet). Every figure
is hand-computed from the printed lines, not a CRA example. Every input is optional, a blank read as
0, so each case names only the figures it gives.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import CapabilityContractError, InputAboveBoundError
from tests.schedule_15_support import line, schedule_15

D = Decimal

# year, figures given, line 57. The kind names are those of `ca/fhsa_<name>`.
CASES: list[tuple[int, dict[str, str], str]] = [
    # 8,000 contributed, no history: line 51 is 8,000 and line 56 is 8,000.
    (2025, {"contributions_in_2025": "8000"}, "8000.00"),
    # Nothing contributed: nothing to deduct.
    (2025, {}, "0.00"),
    # 40,000 deducted in earlier years: line 48 is 0, so line 51 is 0 though 8,000 is contributed.
    (
        2026,
        {
            "contributions_in_2025": "8000",
            "annual_limits_for_2024_and_prior_years": "40000",
            "deductions_for_2024_and_prior_years": "40000",
        },
        "0.00",
    ),
    # A 3,000 transfer from an RRSP: line 50 is 40,000 less 3,000, but line 45 is 5,000, so the
    # 8,000 contributed is held to line 51 of 5,000.
    (2025, {"contributions_in_2025": "8000", "rrsp_transfers_in_2025": "3000"}, "5000.00"),
    # Unused contributions of 2,500 from earlier years raise line 56 to 10,500; line 51 is the
    # 8,000 annual limit plus 4,000 of earlier limits less 1,000 deducted.
    (
        2025,
        {
            "contributions_in_2025": "8000",
            "unused_contributions_brought_forward": "2500",
            "annual_limits_for_2024_and_prior_years": "4000",
            "deductions_for_2024_and_prior_years": "1000",
        },
        "10500.00",
    ),
]
IDS = [
    "contributions",
    "none",
    "lifetime-exhausted",
    "rrsp-transfer",
    "unused-brought-forward",
]


@pytest.mark.parametrize(("year", "given", "expected"), CASES, ids=IDS)
def test_line_57_is_the_fhsa_deduction(
    tmp_path: Path, year: int, given: dict[str, str], expected: str
) -> None:
    assert line(schedule_15(tmp_path, year, **given), "deduction") == D(expected)


def test_the_lines_between_are_the_printed_sums_and_differences(tmp_path: Path) -> None:
    sheet = schedule_15(
        tmp_path,
        2025,
        contributions_in_2025="9000",
        contributions_in_2025_after_first_qualifying_withdrawal="1500",
        designated_withdrawals_in_2025="2000",
        rrsp_transfers_in_2025="3000",
        annual_limits_for_2024_and_prior_years="6000",
        deductions_for_2024_and_prior_years="5000",
        unused_contributions_brought_forward="700",
    )

    # Line 3 is 7,500, line 5 is 7,500, line 12 is 500, line 13 is 7,000 and line 16 is 8,000, so
    # line 23 is 3,000, line 39 is 5,000 and line 40 is 5,000 (line 41). Line 43 is 11,000, line 45
    # is 6,000, line 48 is 35,000, line 50 is 32,000, line 51 is 6,000, line 54 is 8,200, line 56
    # is 7,700 and line 57 the lesser of lines 56 and 51.
    assert line(sheet, "annual_limit") == D("5000.00")
    assert line(sheet, "total_annual_limits") == D("11000.00")
    assert line(sheet, "annual_limits_less_deductions") == D("6000.00")
    assert line(sheet, "lifetime_limit") == D("40000.00")
    assert line(sheet, "lifetime_limit_less_deductions") == D("35000.00")
    assert line(sheet, "lifetime_limit_less_deductions_and_transfers") == D("32000.00")
    assert line(sheet, "maximum_deduction") == D("6000.00")
    assert line(sheet, "unused_contributions_plus_contributions") == D("8200.00")
    assert line(sheet, "contributions_available") == D("7700.00")
    assert line(sheet, "deduction") == D("6000.00")


def test_a_deduction_the_filer_gives_is_line_57_and_may_be_less_than_the_maximum(
    tmp_path: Path,
) -> None:
    sheet = schedule_15(tmp_path, 2025, contributions_in_2025="8000", contributions_deducted="5000")

    assert line(sheet, "maximum_deduction") == D("8000.00")
    assert line(sheet, "deduction") == D("5000.00")


def test_a_deduction_above_line_51_is_refused(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        schedule_15(tmp_path, 2025, contributions_in_2025="8000", contributions_deducted="8000.01")


def test_a_deduction_above_the_contributions_available_is_refused(tmp_path: Path) -> None:
    # Line 56 is 3,000 while line 51 is 7,000 (the 4,000 of earlier room is still available).
    with pytest.raises(InputAboveBoundError):
        schedule_15(
            tmp_path,
            2025,
            contributions_in_2025="3000",
            carryforward_for_2025="4000",
            annual_limits_for_2024_and_prior_years="4000",
            contributions_deducted="3000.01",
        )


@pytest.mark.parametrize(
    "given",
    [
        {"designated_withdrawals_in_2025": "5000"},
        {
            "contributions_in_2025": "8000",
            "annual_limits_for_2024_and_prior_years": "4000",
            "deductions_for_2024_and_prior_years": "50000",
        },
    ],
    ids=["line-56-negative", "line-51-negative"],
)
def test_a_blank_deduction_is_refused_when_nothing_is_allowed(
    tmp_path: Path, given: dict[str, str]
) -> None:
    # Figures that contradict each other leave no deduction to take, so the return is refused.
    with pytest.raises(CapabilityContractError):
        schedule_15(tmp_path, 2025, **given)
