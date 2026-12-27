"""Schedule 6 (Quebec edition 5005-S6, 2025) for a filer under 19: the opening condition, from the
salary, the year of birth and the optional answers.

Form text: CRA 5005-S6 (2025), page 1, raw text under canada.ca/content/dam/cra-
arc/formspubs/pbg/5005-s6/: "Complete this schedule if you met all of the following conditions in
2025: ... You were, at the end of the year, 19 years of age or older, or you resided with your
spouse or common-law partner or your child". A filer born after 2006 (under 19 on 31 December 2025)
is paid as a filer 19 or older only by residing with a spouse or common-law partner (the T1 form's
answer, less a partner who died on or before June 30, who died after June 30 without the filer
cohabiting, or from whom the filer was separate and apart) or by having an eligible dependant (line
38100); one who has neither, or leaves the answers out, has no benefit. At $20,000 the benefit of a
filer 19 or older is 2,679.07 (the Quebec figures of lines 17 to 26, see `test_schedule_6.py`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.end_to_end.test_schedule_6 import (
    DEPENDANT,
    FORM,
    FORM_PART,
    HEADER,
    PARENT_OF_A_CHILD,
)
from tests.jurisdictions.ca_qc.support import (
    T1_BIRTH_YEAR_PARTS,
    quebec_kinds,
    schedule_6_parts,
    schedule_8_parts,
)

D = Decimal
T1_PARTS = sorted(
    path.name
    for pattern in ("t1_employment_income*.yaml", "t1_taxable_income*.yaml")
    for path in QUEBEC_PARTS.glob(pattern)
)


def _benefit(
    take_home_service: TakeHomeService,
    birth_year: int,
    spouse: int | None = None,
    dependant: int | None = None,
    partner_answers: dict[str, int] | None = None,
) -> Decimal:
    answers: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("20000")),
        Artifact(BIRTH_YEAR, birth_year),
    ]
    if spouse is not None:
        answers.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
        answers.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)))
    if dependant is not None:
        answers.append(Artifact(quebec_kinds().kind(DEPENDANT), dependant))
        answers.append(Artifact(quebec_kinds().kind(PARENT_OF_A_CHILD), dependant))
    for name, value in (partner_answers or {}).items():
        answers.append(Artifact(quebec_kinds().kind(name), value))
    worksheets = take_home_service(
        HEADER, FORM_PART, *schedule_6_parts(), *schedule_8_parts(), *T1_PARTS, *T1_BIRTH_YEAR_PARTS
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(answers)))
    (sheet,) = worksheets[FORM]
    benefit: Decimal = sheet.get(quebec_kinds().kind("ca-qc/cwb_benefit_line_28")).value
    return benefit


def test_a_filer_born_in_2006_is_19_and_is_paid(take_home_service: TakeHomeService) -> None:
    assert _benefit(take_home_service, 2006) == D("2679.07")


def test_a_filer_under_19_with_no_answers_is_paid_nothing(
    take_home_service: TakeHomeService,
) -> None:
    assert _benefit(take_home_service, 2007) == D("0.00")


def test_a_filer_under_19_who_answers_no_to_both_is_paid_nothing(
    take_home_service: TakeHomeService,
) -> None:
    assert _benefit(take_home_service, 2007, 0, 0) == D("0.00")


@pytest.mark.parametrize(("spouse", "dependant"), [(None, 1), (0, 1)])
def test_a_filer_under_19_with_an_eligible_dependant_is_paid_as_a_filer_19_or_older(
    take_home_service: TakeHomeService, spouse: int | None, dependant: int | None
) -> None:
    # Line 21 is the eligible dependant figure of $2,044.00 (line 20 is less than that at $20,000).
    assert _benefit(take_home_service, 2007, spouse, dependant) == D("945.31")


@pytest.mark.parametrize(("spouse", "dependant"), [(1, None), (1, 0)])
def test_a_filer_under_19_with_a_spouse_is_paid_the_eligible_spouse_figures(
    take_home_service: TakeHomeService, spouse: int | None, dependant: int | None
) -> None:
    # Line 22 is line 21's $5,943.38 (line 20 is 37.3% of $16,400, over it); line 25 is below the
    # eligible spouse threshold of $21,787.19, so nothing is reduced.
    assert _benefit(take_home_service, 2007, spouse, dependant) == D("5943.38")


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        ({"ca-qc/cwb_resided_with_child": 1}, "2679.07"),
        ({"ca-qc/cwb_resided_with_child": 0}, "0.00"),
        # A child eligible for the CWB is no eligible dependant, and no child resided with either.
        ({PARENT_OF_A_CHILD: 1, "ca-qc/cwb_dependant_eligible_for_cwb": 1}, "0.00"),
        (
            {
                PARENT_OF_A_CHILD: 1,
                "ca-qc/cwb_dependant_eligible_for_cwb": 1,
                "ca-qc/cwb_eligible_dependant_line_38100": 0,
                "ca-qc/cwb_resided_with_child": 1,
            },
            "2679.07",
        ),
    ],
)
def test_a_filer_under_19_is_paid_when_they_resided_with_their_child(
    take_home_service: TakeHomeService, answers: dict[str, int], expected: str
) -> None:
    assert _benefit(take_home_service, 2007, partner_answers=answers) == D(expected)


def test_a_filer_under_19_with_a_spouse_and_an_eligible_dependant_is_paid_the_both_figures(
    take_home_service: TakeHomeService,
) -> None:
    assert _benefit(take_home_service, 2007, 1, 1) == D("3808.23")


@pytest.mark.parametrize(("spouse", "dependant"), [(2, None), (None, 2)])
def test_an_answer_above_1_is_refused(
    take_home_service: TakeHomeService, spouse: int | None, dependant: int | None
) -> None:
    with pytest.raises(InputAboveBoundError):
        _benefit(take_home_service, 2007, spouse, dependant)


@pytest.mark.parametrize(
    "answer",
    [
        "ca-qc/cwb_partner_died_on_or_before_june_30",
        "ca-qc/cwb_partner_separate_and_apart_90_days",
        "ca-qc/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death",
    ],
)
def test_a_filer_under_19_whose_partner_is_not_one_they_resided_with_is_paid_nothing(
    take_home_service: TakeHomeService, answer: str
) -> None:
    assert _benefit(take_home_service, 2007, 1, partner_answers={answer: 1}) == D("0.00")


def test_a_filer_under_19_with_a_dependant_and_a_partner_not_resided_with_is_paid(
    take_home_service: TakeHomeService,
) -> None:
    benefit = _benefit(
        take_home_service,
        2007,
        1,
        1,
        {"ca-qc/cwb_partner_separate_and_apart_90_days": 1},
    )
    assert benefit == D("945.31")
