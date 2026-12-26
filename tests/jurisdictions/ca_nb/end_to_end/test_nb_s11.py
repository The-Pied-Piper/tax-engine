"""Schedule NB(S11) (2025, tuition and education amounts) and NB428 line 35, through the real
engine, from typed figures.

Form text (CRA 5004-s11-25e.txt, Schedule NB(S11)): "Line 3: Line 1 plus line 2"; "Enter the amount
from line 26000 of your return on line 4 if it is $51,306 or less. If it is more than $51,306,
enter the result of the following calculation: Amount from line 8 of your Form NB428 divided by
9.4%" (line 4); "Line 5: Enter the amount from line 33 of your Form NB428."; "Line 6: Line 4 minus
line 5 (if negative, enter "0")"; "Line 7: Enter whichever is less: amount from line 1 or line 6.";
"Line 8: Line 6 minus line 7"; "Line 9: Enter whichever is less: amount from line 2 or line 8.";
"Line 10: Line 7 plus line 9 Enter this amount on line 58560 of your Form NB428." NB428 line 35:
"Your tuition and education amounts (attach Schedule NB(S11))"; line 38: "Add lines 33 to 37.".
Back: "Line 13: Line 11 minus line 12" (lines 11 and 12 are lines 3 and 10); "Line 14: Amount
from line 2 of the previous page (maximum $5,000)"; "Line 16: Line 14 minus line 15 (if negative,
enter "0")" (line 15 is line 9); "Line 17 and line 59200: ... (cannot be more than the amount at
line 16)"; "Line 18: Line 13 minus line 17".

Hand-computed at a $70,000 salary: taxable income is over $51,306, so line 4 is NB428 line 8
(7,346.80) divided by 9.4% = 78,157.66 (to the cent); line 5 is line 33 (17,765.23); line 6 is
60,392.43. At a $30,000 salary the taxable income is under $51,306, so line 4 is line 26000 itself
(30,000.00 less the enhanced CPP deduction of 265.00, 1% of the 26,500.00 over 3,500.00).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_nb.catalog as nb
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError, SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME

D = Decimal
NEW_BRUNSWICK = JurisdictionCode("CA-NB")
LINES = (
    nb.NB_S11_TOTAL_AVAILABLE_LINE_3,
    nb.NB_S11_INCOME_BASE_LINE_4,
    nb.NB_S11_CREDITS_LINE_5,
    nb.NB_S11_INCOME_BASE_LESS_CREDITS_LINE_6,
    nb.NB_S11_UNUSED_AMOUNTS_CLAIMED_LINE_7,
    nb.NB_S11_REMAINDER_LINE_8,
    nb.NB_S11_TUITION_AMOUNT_LINE_9,
    nb.NB_S11_AMOUNT_CLAIMED_LINE_10,
)


BACK_LINES = (
    nb.NB_S11_TOTAL_UNUSED_LINE_13,
    nb.NB_S11_TRANSFERABLE_MAXIMUM_LINE_14,
    nb.NB_S11_AVAILABLE_TO_TRANSFER_LINE_16,
    nb.NB_S11_AMOUNT_TRANSFERRED_CHECKED_LINE_17,
    nb.NB_S11_CARRY_FORWARD_LINE_18,
)


def _back(
    line_1: str,
    line_2: str,
    line_17: str | None,
    answers: tuple[str | None, str | None] = (None, None),
) -> list[Decimal]:
    """Lines 13, 14, 16, 17 and 18 of a $70,000 salary; `answers` are the transfer to a parent or
    grandparent and the spouse's claim."""
    artifacts: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("70000")),
        Artifact(nb.NB_S11_UNUSED_AMOUNTS_LINE_1, D(line_1)),
        Artifact(nb.NB_S11_FEDERAL_TUITION_LINE_2, D(line_2)),
    ]
    if line_17 is not None:
        artifacts.append(Artifact(nb.NB_S11_AMOUNT_TRANSFERRED_LINE_17, D(line_17)))
    parent, spouse = answers
    if parent is not None:
        artifacts.append(Artifact(nb.NB_S11_TRANSFER_TO_PARENT_OR_GRANDPARENT_LINE_17, int(parent)))
    if spouse is not None:
        artifacts.append(Artifact(nb.NB_S11_SPOUSE_CLAIMS_YOU_LINE_17, int(spouse)))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NEW_BRUNSWICK, 2025, tuple(artifacts))
    )
    (s11,) = worksheets["ca-nb/nb_s11"]
    return [D(s11.get(kind).value) for kind in BACK_LINES]


def _run(
    salary: str, line_1: str | None, line_2: str | None
) -> tuple[list[Decimal], Decimal, Decimal]:
    """Lines 3 to 10, then NB428 line 35 and line 38."""
    artifacts = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if line_1 is not None:
        artifacts.append(Artifact(nb.NB_S11_UNUSED_AMOUNTS_LINE_1, D(line_1)))
    if line_2 is not None:
        artifacts.append(Artifact(nb.NB_S11_FEDERAL_TUITION_LINE_2, D(line_2)))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NEW_BRUNSWICK, 2025, tuple(artifacts))
    )
    (s11,) = worksheets["ca-nb/nb_s11"]
    (credits,) = worksheets["ca-nb/nb428_tax"]
    return (
        [D(s11.get(kind).value) for kind in LINES],
        D(credits.get(nb.NB428_TUITION_AND_EDUCATION_AMOUNTS_LINE_35).value),
        D(credits.get(nb.NB428_CREDITS_SUBTOTAL_LINE_38).value),
    )


@pytest.mark.parametrize(
    ("salary", "line_1", "line_2", "lines", "line_38"),
    [
        # Nothing entered: lines 1 and 2 are 0, so nothing is claimed.
        (
            "70000",
            None,
            None,
            ["0", "78157.66", "17765.23", "60392.43", "0", "60392.43", "0", "0"],
            "17765.23",
        ),
        # Unused amounts of 3,000.00: line 7 is line 1, and line 9 has no line 2 to claim.
        (
            "70000",
            "3000",
            None,
            ["3000", "78157.66", "17765.23", "60392.43", "3000", "57392.43", "0", "3000"],
            "20765.23",
        ),
        # A federal tuition amount of 2,500.00 is claimed on line 9 as the 2025 tuition amount.
        (
            "70000",
            "3000",
            "2500",
            ["5500", "78157.66", "17765.23", "60392.43", "3000", "57392.43", "2500", "5500"],
            "23265.23",
        ),
        # Unused amounts over line 6: line 7 is held to line 6, nothing is left for line 9.
        (
            "70000",
            "90000",
            "2500",
            ["92500", "78157.66", "17765.23", "60392.43", "60392.43", "0", "0", "60392.43"],
            "78157.66",
        ),
    ],
)
def test_the_schedule_lines_reach_nb428_line_35_and_line_38(
    salary: str,
    line_1: str | None,
    line_2: str | None,
    lines: list[str],
    line_38: str,
) -> None:
    schedule, line_35, subtotal = _run(salary, line_1, line_2)

    assert schedule == [D(v) for v in lines]
    assert line_35 == schedule[-1]
    assert subtotal == D(line_38)


def test_at_or_under_the_threshold_line_4_is_the_taxable_income() -> None:
    schedule, _, _ = _run("30000", "1000", None)

    assert schedule[1] == D("29735.00")


def test_a_fraction_of_a_cent_on_line_1_is_refused() -> None:
    with pytest.raises(SubCentAmountError):
        _run("70000", "1000.005", None)


@pytest.mark.parametrize(
    ("line_1", "line_2", "line_17", "lines"),
    [
        # Nothing transferred: line 18 is line 13. Line 6 is 60,392.43, all used by line 1 (line 7),
        # and line 8 is 0, so line 9 is 0 and line 16 is line 14 (the printed 5,000 maximum).
        ("90000", "8000", None, ["37607.57", "5000", "5000", "0", "37607.57"]),
        # Line 17 is taken off line 13 to give line 18.
        ("90000", "8000", "2000", ["37607.57", "5000", "5000", "2000", "35607.57"]),
        # The whole of line 16 may be transferred.
        ("90000", "8000", "5000", ["37607.57", "5000", "5000", "5000", "32607.57"]),
        # Line 2 is all used on line 9, so there is nothing left on line 16 and line 13 is 0.
        ("0", "2500", None, ["0", "2500", "0", "0", "0"]),
    ],
)
def test_the_back_lines_13_to_18(
    line_1: str, line_2: str, line_17: str | None, lines: list[str]
) -> None:
    assert _back(line_1, line_2, line_17) == [D(v) for v in lines]


def test_a_transfer_above_line_16_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _back("90000", "8000", "5000.01")


def test_a_fraction_of_a_cent_on_line_17_is_refused() -> None:
    with pytest.raises(SubCentAmountError):
        _back("90000", "8000", "100.005")


@pytest.mark.parametrize(
    ("parent", "spouse"),
    [(None, None), ("1", None), (None, "1"), ("1", "0"), ("0", "1"), ("0", "0")],
)
def test_the_note_does_not_bar_a_transfer_unless_both_answers_are_yes(
    parent: str | None, spouse: str | None
) -> None:
    lines = _back("90000", "8000", "2000", (parent, spouse))

    assert lines[3] == D("2000")


def test_a_transfer_to_a_parent_while_the_spouse_claims_you_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _back("90000", "8000", "2000", ("1", "1"))


def test_nothing_transferred_is_not_refused_when_both_answers_are_yes() -> None:
    assert _back("90000", "8000", None, ("1", "1")) == [
        D(v) for v in ["37607.57", "5000", "5000", "0", "37607.57"]
    ]


@pytest.mark.parametrize("answers", [("2", None), (None, "2")])
def test_an_answer_above_1_is_refused(answers: tuple[str | None, str | None]) -> None:
    with pytest.raises(InputAboveBoundError):
        _back("90000", "8000", "2000", answers)
