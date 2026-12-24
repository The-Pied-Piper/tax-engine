"""BC479 (2025) lines 9, 10 and 44, the check part `bc479_exclusions_check.yaml`: each answer is
checked once with `ca/yes_or_no_count`, then one `ca/count_by_conditions` per credit. The behaviour
is checked end to end in `end_to_end/test_bc479_exclusions.py`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_bc

BC479 = "ca-bc/bc479"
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
PARTNER_INCARCERATED = "ca-bc/bc479_partner_incarcerated"
PARTNER_EXEMPTED = "ca-bc/bc479_partner_exempted_from_income_tax"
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
    PARTNER_INCARCERATED,
    PARTNER_EXEMPTED,
    PARTNER_DIED,
    PARTNER_CLAIMING_SALES,
    PARTNER_CLAIMING_RENTERS,
)
SALES_ALLOWED = "ca-bc/bc479_sales_tax_credit_not_barred"
RENTERS_ALLOWED = "ca-bc/bc479_renters_credit_not_barred"
SPOUSE_ALLOWED = "ca-bc/bc479_spouse_credit_not_barred"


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
        "Spouse or common-law partner incarcerated",
        "Spouse or common-law partner exempted from income tax",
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
                PARTNER_CONFINED,
                PARTNER_EXEMPT,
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
                    f"{PARTNER_INCARCERATED}_checked",
                    f"{PARTNER_EXEMPTED}_checked",
                ],
                "amounts": [],
            },
            "produces": {"output": SPOUSE_ALLOWED},
        },
    ]
