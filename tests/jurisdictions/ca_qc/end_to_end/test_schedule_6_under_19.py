"""Schedule 6 (Quebec edition 5005-S6, 2025) for a filer under 19: the opening condition, from the
salary, the year of birth and the two optional answers.

Form text: CRA 5005-S6 (2025), page 1, raw text under
canada.ca/content/dam/cra-arc/formspubs/pbg/5005-s6/: "Complete this schedule if you met all of
the following conditions in 2025: ... You were, at the end of the year, 19 years of age or older,
or you resided with your spouse or common-law partner or your child". The Quebec T1 form takes the
same two optional yes or no answers as the federal one (a spouse or common-law partner on 31
December, a parent of a child), so a filer born after 2006 (under 19 on 31 December 2025) who
answers yes to either is paid as a filer 19 or older, and one who answers no to both, or leaves
them out, has no benefit. At $20,000 the benefit of a filer 19 or older is 2,679.07 (the Quebec
figures of lines 17 to 26, see `test_schedule_6.py`).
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
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.end_to_end.test_schedule_6 import FORM, FORM_PART, HEADER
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
    parent: int | None = None,
    partner_answers: dict[str, int] | None = None,
) -> Decimal:
    answers: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("20000")),
        Artifact(BIRTH_YEAR, birth_year),
    ]
    if spouse is not None:
        answers.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
        answers.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)))
    if parent is not None:
        answers.append(Artifact(PARENT_OF_A_CHILD, parent))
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


@pytest.mark.parametrize(("spouse", "parent"), [(None, 1), (0, 1)])
def test_a_filer_under_19_who_is_a_parent_is_paid_as_a_filer_19_or_older(
    take_home_service: TakeHomeService, spouse: int | None, parent: int | None
) -> None:
    assert _benefit(take_home_service, 2007, spouse, parent) == D("2679.07")


@pytest.mark.parametrize(("spouse", "parent"), [(1, None), (1, 1), (1, 0)])
def test_a_filer_under_19_with_a_spouse_is_paid_the_eligible_spouse_figures(
    take_home_service: TakeHomeService, spouse: int | None, parent: int | None
) -> None:
    # Line 22 is line 21's $5,943.38 (line 20 is 37.3% of $16,400, over it); line 25 is below the
    # eligible spouse threshold of $21,787.19, so nothing is reduced.
    assert _benefit(take_home_service, 2007, spouse, parent) == D("5943.38")


@pytest.mark.parametrize(("spouse", "parent"), [(2, None), (None, 2)])
def test_an_answer_above_1_is_refused(
    take_home_service: TakeHomeService, spouse: int | None, parent: int | None
) -> None:
    with pytest.raises(InputAboveBoundError):
        _benefit(take_home_service, 2007, spouse, parent)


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


def test_a_filer_under_19_whose_partner_is_not_one_they_resided_with_but_is_a_parent_is_paid(
    take_home_service: TakeHomeService,
) -> None:
    benefit = _benefit(
        take_home_service,
        2007,
        1,
        1,
        {"ca-qc/cwb_partner_separate_and_apart_90_days": 1},
    )
    assert benefit == D("2679.07")
