"""Form BC479 (2025 and 2026) lines 9, 10 and 44 with the guide's printed conditions that bar a
credit, optional yes or no answers (1 for yes, a blank read as 0, above 1 refused): the real
British Columbia manifest composed end to end.

The BC guide, CRA 5010-PC. Sales tax credit: "You or your spouse are not eligible for this credit
if any of the following conditions apply to either of you: ... You were confined to a prison or a
similar institution at the end of the year and you have been confined for more than six months in
total for the year that you are claiming the credit / You were exempt from income tax at the end of
the year"; "Do not claim this credit on a return for a person who died in 2025"; "The British
Columbia sales tax credit cannot be claimed on your pre-bankruptcy return or in-bankruptcy return";
"You can claim this credit if, on December 31, 2025, you were a resident of British Columbia".
Renter's tax credit: "You are not eligible for this credit if any of the following conditions
applies: You were confined to a prison or similar institution ... / You were an employee of a
foreign country or were a family member or servant of the employee of a foreign country"; the same
sentences for a person who died and for a bankruptcy return; "You were a resident of British
Columbia at the end of December 31 of the year for which you are claiming the credit". The
confined, died, bankruptcy and residence answers are shared by both credits; the exempt answer
bars the sales tax credit only and the foreign country answer the renter's tax credit only.

Partner answers (guide 5010-PC, lines 523-549 and 872-912): a partner who is not a resident on
December 31, who died in the year, who is confined or who is exempt from income tax bars line 10
only (the guide prints a $21,750 cutoff for such a partner, which line 10 being 0 gives). A partner
claiming the sales tax credit for both bars lines 9 and 10, and claiming the renter's tax credit for
both bars line 44.

Figures are hand-computed from the printed form (not a CRA example): at a salary of $10,000, born
in 1980, with a spouse and 12 months of rent, line 9 is 75.00, line 10 is 75.00 and line 44 is
400.00. A barred credit is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_bc
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_bc.catalog import BC479_RENTERS_MONTHS_LINE_37
from tax_engine.registrations import artifact_kinds
from tests.kinds import non_negative

D = Decimal
BC479 = "ca-bc/bc479"
LINE_9 = "ca-bc/bc479_basic_sales_tax_credit_line_9"
LINE_10 = "ca-bc/bc479_spouse_credit_line_10"
LINE_44 = "ca-bc/bc479_renters_credit_line_44"
BC_PARTS = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests" / "2025"

CONFINED = "ca-bc/bc479_confined_to_prison_over_six_months"
DIED = "ca-bc/bc479_return_of_a_person_who_died"
BANKRUPT = "ca-bc/bc479_bankruptcy_return"
NOT_RESIDENT = "ca-bc/bc479_not_resident_on_december_31"
EXEMPT = "ca-bc/bc479_exempt_from_income_tax"
FOREIGN = "ca-bc/bc479_foreign_country_employee"
PARTNER_NOT_RESIDENT = "ca-bc/bc479_partner_not_resident_on_december_31"
PARTNER_CONFINED = "ca-bc/bc479_partner_confined_to_prison_over_six_months"
PARTNER_EXEMPT = "ca-bc/bc479_partner_exempt_from_income_tax"
PARTNER_DIED = "ca-bc/bc479_partner_died_in_the_year"
PARTNER_CLAIMING_SALES = "ca-bc/bc479_partner_claiming_sales_tax_credit"
PARTNER_CLAIMING_RENTERS = "ca-bc/bc479_partner_claiming_renters_credit"
ANSWERS = (
    CONFINED,
    DIED,
    BANKRUPT,
    NOT_RESIDENT,
    EXEMPT,
    FOREIGN,
    PARTNER_NOT_RESIDENT,
    PARTNER_CONFINED,
    PARTNER_EXEMPT,
    PARTNER_DIED,
    PARTNER_CLAIMING_SALES,
    PARTNER_CLAIMING_RENTERS,
)
SALES_ALLOWED = "ca-bc/bc479_sales_tax_credit_not_barred"
RENTERS_ALLOWED = "ca-bc/bc479_renters_credit_not_barred"
SPOUSE_ALLOWED = "ca-bc/bc479_spouse_credit_not_barred"


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _bc479(year: int, *answers: tuple[str, int]) -> Worksheet:
    given: tuple[Artifact[Any], ...] = (
        Artifact(EMPLOYMENT_INCOME, D("10000")),
        Artifact(BIRTH_YEAR, 1980),
        Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1),
        Artifact(BC479_RENTERS_MONTHS_LINE_37, 12),
        *(Artifact(artifact_kinds().kind(name), value) for name, value in answers),
    )
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), year, given)
    )
    (bc479,) = worksheets[BC479]
    return bc479


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("answer", "line_9", "line_10", "line_44"),
    [
        (CONFINED, "0.00", "0.00", "0.00"),
        (DIED, "0.00", "0.00", "0.00"),
        (BANKRUPT, "0.00", "0.00", "0.00"),
        (NOT_RESIDENT, "0.00", "0.00", "0.00"),
        (EXEMPT, "0.00", "0.00", "400.00"),
        (FOREIGN, "75.00", "75.00", "0.00"),
        (PARTNER_NOT_RESIDENT, "75.00", "0.00", "400.00"),
        (PARTNER_CONFINED, "75.00", "0.00", "400.00"),
        (PARTNER_EXEMPT, "75.00", "0.00", "400.00"),
        (PARTNER_DIED, "75.00", "0.00", "400.00"),
        (PARTNER_CLAIMING_SALES, "0.00", "0.00", "400.00"),
        (PARTNER_CLAIMING_RENTERS, "75.00", "75.00", "0.00"),
    ],
)
def test_a_yes_answer_bars_the_credits_it_is_printed_for(
    year: int, answer: str, line_9: str, line_10: str, line_44: str
) -> None:
    sheet = _bc479(year, (answer, 1))

    assert str(_figure(sheet, LINE_9)) == line_9
    assert str(_figure(sheet, LINE_10)) == line_10
    assert str(_figure(sheet, LINE_44)) == line_44


@pytest.mark.parametrize("answer", ANSWERS)
def test_an_answer_of_0_bars_nothing(answer: str) -> None:
    sheet = _bc479(2025, (answer, 0))

    assert _figure(sheet, LINE_9) == D("75.00")
    assert _figure(sheet, LINE_10) == D("75.00")
    assert _figure(sheet, LINE_44) == D("400.00")


def test_an_answer_above_1_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _bc479(2025, (BANKRUPT, 2))


def test_the_inputs_part_declares_twelve_optional_count_inputs() -> None:
    part = yaml.safe_load((BC_PARTS / "bc479_exclusions_input.yaml").read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": BC479}
    assert [declaration["name"] for declaration in part["inputs"]] == list(ANSWERS)
    for declaration in part["inputs"]:
        assert declaration["required"] is False
        assert declaration["default"] is None
        assert "unit" not in declaration


@pytest.mark.parametrize("name", [*ANSWERS, SALES_ALLOWED, RENTERS_ALLOWED, SPOUSE_ALLOWED])
def test_the_answers_and_the_counts_are_registered_non_negative_count_kinds(name: str) -> None:
    kind = artifact_kinds().kind(name)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)


def test_the_check_part_checks_each_answer_once_and_counts_each_credit() -> None:
    part = yaml.safe_load((BC_PARTS / "bc479_exclusions_check.yaml").read_text(encoding="utf-8"))
    titles = (
        (
            "Confined to a prison or similar institution at the end of the year and for more "
            "than six months in total for the year"
        ),
        "Return of a person who died in 2025",
        "Pre-bankruptcy return or in-bankruptcy return",
        "Not a resident of British Columbia on December 31",
        "Exempt from income tax at the end of the year",
        "Employee of a foreign country, or family member or servant of one",
        "Spouse or common-law partner not a resident of British Columbia on December 31",
        (
            "Spouse or common-law partner confined to a prison or similar institution at the end "
            "of the year and for more than six months in total for the year"
        ),
        "Spouse or common-law partner exempt from income tax at the end of the year",
        "Spouse or common-law partner died in the year",
        "Spouse or common-law partner is claiming the sales tax credit for both of you",
        "Spouse or common-law partner is claiming the renter's tax credit for both of you",
    )
    checks: list[dict[str, Any]] = [
        {
            "name": "ca/yes_or_no_count",
            "title": title,
            "consumes": {"count": name},
            "blank": {"count": "0"},
            "produces": {"output": f"{name}_checked"},
        }
        for name, title in zip(ANSWERS, titles, strict=True)
    ]

    def counted(
        title: str, conditions: str, answers: tuple[str, ...], output: str, *unchecked: str
    ) -> dict[str, Any]:
        return {
            "name": "ca/count_by_conditions",
            "title": title,
            "params": {"conditions": conditions},
            "consumes": {
                "counts": [*(f"{name}_checked" for name in answers), *unchecked],
                "amounts": [],
            },
            "produces": {"output": output},
        }

    assert part["form"] == {"name": BC479}
    assert part["capabilities"] == [
        *checks,
        counted(
            "Sales tax credit not barred",
            "ca-bc/sales_tax_credit_exclusions",
            (
                CONFINED,
                DIED,
                BANKRUPT,
                NOT_RESIDENT,
                EXEMPT,
                PARTNER_CLAIMING_SALES,
            ),
            SALES_ALLOWED,
        ),
        counted(
            "Renter's tax credit not barred",
            "ca-bc/renters_credit_exclusions",
            (CONFINED, DIED, BANKRUPT, NOT_RESIDENT, FOREIGN, PARTNER_CLAIMING_RENTERS),
            RENTERS_ALLOWED,
        ),
        {
            "name": "ca/count_by_conditions",
            "title": "Spouse or common-law partner credit not barred",
            "params": {"conditions": "ca-bc/spouse_credit_exclusions"},
            "consumes": {
                "counts": [
                    f"{PARTNER_NOT_RESIDENT}_checked",
                    f"{PARTNER_DIED}_checked",
                    "ca-bc/bc479_sales_tax_credit_not_barred",
                    f"{PARTNER_CONFINED}_checked",
                    f"{PARTNER_EXEMPT}_checked",
                ],
                "amounts": [],
            },
            "produces": {"output": SPOUSE_ALLOWED},
        },
    ]
