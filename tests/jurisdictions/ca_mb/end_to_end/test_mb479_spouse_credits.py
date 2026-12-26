"""MB479 (2025) lines 9 to 12, the spouse or common-law partner credits, through the real engine.

Form text (Form MB479, CRA 5007-TC, 5007-tc-25e.txt): line 9 "Basic credit for spouse or common-law
partner Claim $195", line 10 "Age credit for spouse or common-law partner (if they were born in 1960
or earlier) Claim $113", line 11 "Disability credit for spouse or common-law partner Claim $113",
line 12 "Add lines 9 to 11.", then line 17 "Add lines 7, 8, and 12 to 16. Total credits". Line 9
is 195.00 when the T1's spouse or common-law partner answer is yes (guide 5007-PC: "Claim $195 if
you had a spouse or common-law partner at the end of the year"), else 0.00. Lines 10 and 11 are the
caller's optional inputs (blank when left out); line 12 and the total are computed. Line 9 is 0.00
when the spouse was confined to a prison or a similar institution (an optional answer), and, as
the credit is part of the personal tax credit, when any of line 7's six conditions is answered yes.

The hand figures are asserted (not a CRA example): line 7 is 195.00, so a spouse answer of yes and
line 11 claimed give 195 + 113 = 308.00 on line 12 and 195 + 308 = 503.00 on line 17.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_mb.catalog as mb
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
from tax_engine.registrations import artifact_kinds

D = Decimal
MANITOBA = JurisdictionCode("CA-MB")


def _mb479(
    salary: str,
    spouse: int | None = None,
    answers: dict[str, int] | None = None,
    year: int = 2025,
    birth_year: int | None = None,
    **given: str,
) -> Worksheet:
    """The MB479 sheet; `answers` gives the optional yes or no answers by identifier."""
    inputs = {
        "line_10": mb.MB479_AGE_CREDIT_SPOUSE_CLAIM_LINE_10,
        "line_11": mb.MB479_DISABILITY_CREDIT_SPOUSE_CLAIM_LINE_11,
    }
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    artifacts += [Artifact(inputs[name], D(value)) for name, value in given.items()]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    if spouse is not None:
        artifacts.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
        artifacts.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)))
    for identifier, answer in (answers or {}).items():
        kind = artifact_kinds().kind(identifier)
        assert isinstance(kind, CountKind)
        artifacts.append(Artifact(kind, answer))
    (sheet,) = build_tax_computation().compute(
        TaxCalculationRequest(MANITOBA, year, tuple(artifacts))
    )["ca-mb/mb479"]
    return sheet


def _value(sheet: Worksheet, kind: AmountKind) -> Decimal:
    value = sheet.get(kind).value
    assert isinstance(value, Decimal)
    return value


def test_a_salary_only_caller_has_no_spouse_credits() -> None:
    sheet = _mb479("70000")

    assert _value(sheet, mb.MB479_BASIC_CREDIT_SPOUSE_LINE_9) == D("0.00")
    assert _value(sheet, mb.MB479_SPOUSE_CREDITS_LINE_12) == D("0.00")
    assert _value(sheet, mb.MB479_TOTAL_CREDITS_LINE_17) == D("195.00")


def test_line_12_adds_lines_9_to_11() -> None:
    sheet = _mb479("70000", spouse=1, line_10="113", line_11="113")

    assert _value(sheet, mb.MB479_SPOUSE_CREDITS_LINE_12) == D("421.00")
    # Line 17: 195.00 + 421.00.
    assert _value(sheet, mb.MB479_TOTAL_CREDITS_LINE_17) == D("616.00")


def test_a_spouse_answer_of_no_claims_no_line_9() -> None:
    sheet = _mb479("70000", spouse=0)

    assert _value(sheet, mb.MB479_BASIC_CREDIT_SPOUSE_LINE_9) == D("0.00")
    assert _value(sheet, mb.MB479_TOTAL_CREDITS_LINE_17) == D("195.00")


def test_lines_9_and_11_alone_give_308() -> None:
    sheet = _mb479("70000", spouse=1, line_11="113")

    assert _value(sheet, mb.MB479_SPOUSE_CREDITS_LINE_12) == D("308.00")
    assert _value(sheet, mb.MB479_TOTAL_CREDITS_LINE_17) == D("503.00")


def test_a_spouse_answer_adds_the_195_of_line_9_to_the_manitoba_credits_of_line_81() -> None:
    # At 10,000 the credits are cut by 1% of the family income less CPP and EI (99.35): line 17 is
    # 195.00 less 99.35 = 95.65 alone, and 390.00 less 99.35 = 290.65 with the spouse answer.
    assert _value(_mb479("10000"), mb.MB479_MANITOBA_CREDITS_LINE_81) == D("95.65")
    assert _value(_mb479("10000", spouse=1), mb.MB479_MANITOBA_CREDITS_LINE_81) == D("290.65")


@pytest.mark.parametrize("year", [2025, 2026])
def test_a_yes_to_the_spouse_confined_answer_takes_line_9_away(year: int) -> None:
    sheet = _mb479(
        "70000",
        spouse=1,
        answers={"ca-mb/mb479_spouse_confined_to_institution_line_9": 1},
        year=year,
    )

    assert _value(sheet, mb.MB479_BASIC_CREDIT_SPOUSE_LINE_9) == D("0.00")
    # Line 7 is not affected: the guide bars the credit for the spouse only.
    assert _value(sheet, mb.MB479_TOTAL_CREDITS_LINE_17) == D("195.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    "answer",
    [
        "ca-mb/mb479_claimed_as_dependant_line_7",
        "ca-mb/mb479_confined_to_institution_line_7",
        "ca-mb/mb479_spouse_transfer_line_7",
        "ca-mb/mb479_disability_transfer_line_7",
        "ca-mb/mb479_not_resident_line_7",
        "ca-mb/mb479_spouse_claiming_credit_line_7",
    ],
)
def test_a_yes_to_a_line_7_condition_takes_lines_7_and_9_away(year: int, answer: str) -> None:
    sheet = _mb479("70000", spouse=1, answers={answer: 1}, year=year)

    assert _value(sheet, mb.MB479_BASIC_CREDIT_SPOUSE_LINE_9) == D("0.00")
    assert _value(sheet, mb.MB479_TOTAL_CREDITS_LINE_17) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    "answer",
    [
        "ca-mb/mb479_claimed_as_dependant_line_7",
        "ca-mb/mb479_confined_to_institution_line_7",
        "ca-mb/mb479_spouse_transfer_line_7",
        "ca-mb/mb479_disability_transfer_line_7",
        "ca-mb/mb479_not_resident_line_7",
        "ca-mb/mb479_spouse_claiming_credit_line_7",
    ],
)
def test_a_yes_to_a_line_7_condition_takes_every_other_personal_credit_line_away(
    year: int, answer: str
) -> None:
    counts = {
        "ca-mb/mb479_disability_claims_number_line_14": 1,
        "ca-mb/mb479_disabled_dependants_number_line_15": 1,
        "ca-mb/mb479_dependent_children_number_line_16": 1,
    }
    kept = _mb479(
        "70000",
        spouse=1,
        answers=counts,
        year=year,
        birth_year=1950,
        line_10="113",
        line_11="113",
    )
    barred = _mb479(
        "70000",
        spouse=1,
        answers={**counts, answer: 1},
        year=year,
        birth_year=1950,
        line_10="113",
        line_11="113",
    )

    # Line 8 113, lines 10 and 11 113 each, line 14 113, line 15 62, line 16 26, as the form prints.
    assert _value(kept, mb.MB479_AGE_CREDIT_LINE_8) == D("113.00")
    assert _value(kept, mb.MB479_AGE_CREDIT_SPOUSE_LINE_10) == D("113.00")
    assert _value(kept, mb.MB479_DISABILITY_CREDIT_SPOUSE_LINE_11) == D("113.00")
    assert _value(kept, mb.MB479_DISABILITY_CREDIT_LINE_14) == D("113.00")
    assert _value(kept, mb.MB479_DISABLED_DEPENDANTS_CREDIT_LINE_15) == D("62.00")
    assert _value(kept, mb.MB479_DEPENDENT_CHILDREN_CREDIT_LINE_16) == D("26.00")
    for kind in (
        mb.MB479_BASIC_CREDIT_LINE_7,
        mb.MB479_AGE_CREDIT_LINE_8,
        mb.MB479_AGE_CREDIT_SPOUSE_LINE_10,
        mb.MB479_DISABILITY_CREDIT_SPOUSE_LINE_11,
        mb.MB479_DISABILITY_CREDIT_LINE_14,
        mb.MB479_DISABLED_DEPENDANTS_CREDIT_LINE_15,
        mb.MB479_DEPENDENT_CHILDREN_CREDIT_LINE_16,
        mb.MB479_TOTAL_CREDITS_LINE_17,
    ):
        assert _value(barred, kind) == D("0.00")
