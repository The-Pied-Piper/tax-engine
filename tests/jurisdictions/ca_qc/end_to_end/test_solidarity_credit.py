"""The Quebec solidarity tax credit (2025 return, payment period July 2026 to June 2027), as one
chain: the optional answers, the maximum before reduction, the family income (TP-1 line 275) and
the reduction rule, ending in the yearly amount the form exports.

Source: Quebec Ministry of Finance, fiche 110201, Table C.9, and Schedule D (TP-1.D.D-V
(2025-12)). The fiche is a web page, so its figures are a listed check. The chain runs the real
parts of the solidarity form and of the forms it reads: the net income lines of TP-1 (as in the net
income chain tests, with the TP-1 slip figures as plain starting inputs). The salary is $20,000,
$70,000 and $200,000, whose line 275 is 18,635.00, 67,915.00 and 197,506.00. The expected figures
are hand-computed from the printed figures, not an official example: the credit is the maximum
less the reduction (6% of the income over 43,195, or 3% when no housing component is received),
and never less than the QST component less the 3% reduction.

A partner and children (fiche 110201, Table C.9, QST "montant pour conjoint" 363, housing "pour un
couple" 906, "supplément pour enfant" 158 and, in shared custody, 79; Schedule D: the family income
is "line 275 of your return plus, if you had a spouse, line 275 of your spouse's return"). A tenant
with a partner, two children and one child in shared custody, a salary of $70,000 (line 275 of
67,915.00) and a partner net income of 5,000.50: the QST component is 363 + 363 = 726.00, the
housing component 906 + 2 x 158 + 79 = 1,301.00, the maximum 2,027.00, the family income
72,915.50, the income over 43,195 is 29,720.50, 6% of it 1,783.23, so the credit is 2,027.00 -
1,783.23 = 243.77 (the QST component less 3% of it, 726.00 - 891.62, is below 0).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_qc.catalog import (
    SOLIDARITY_CREDIT_AFTER_REDUCTION,
    SOLIDARITY_FAMILY_INCOME,
    SOLIDARITY_MAXIMUM_BEFORE_REDUCTION,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import (
    ALONE,
    ANSWERS_PART,
    CHILDREN,
    FORM,
    OCCUPANTS,
    SHARED_CUSTODY_CHILDREN,
    SPOUSE_ANSWER,
    TENANT,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_net_income_support import (
    HEADER,
    UPSTREAM_PARTS,
)

D = Decimal
PARTS = (
    *UPSTREAM_PARTS,
    "tp1_net_income.yaml",
    "tp1_net_income_line_201.yaml",
    "tp1_net_income_line_248.yaml",
    "tp1_net_income_line_254_inputs.yaml",
    "tp1_net_income_line_254.yaml",
    "tp1_net_income_line_214.yaml",
    "tp1_net_income_line_250.yaml",
    "tp1_net_income_line_215.yaml",
    "tp1_net_income_line_256.yaml",
    "tp1_net_income_line_260_input.yaml",
    "tp1_net_income_line_275.yaml",
    "tp1_net_income_line_276_input.yaml",
    "tp1_net_income_line_278_input.yaml",
    "tp1_net_income_line_279.yaml",
    "tp1_net_income_line_298_inputs.yaml",
    "tp1_net_income_line_298.yaml",
    "tp1_net_income_line_299.yaml",
    "solidarity_credit_amounts.yaml",
    ANSWERS_PART,
    "solidarity_credit_maximum.yaml",
    "solidarity_credit_family_income.yaml",
    "solidarity_credit_reduction.yaml",
)
# The real form declaration: it exports the printed amounts and the credit after the reduction.
FORM_PART = (QUEBEC_PARTS / "solidarity_credit.yaml").read_text(encoding="utf-8")
INCOME = {"20000": "18635.00", "70000": "67915.00", "200000": "197506.00"}


def sheet(
    take_home_service: TakeHomeService,
    salary: str,
    alone: int | None = None,
    tenant: int | None = None,
    occupants: int | None = None,
    spouse: int | None = None,
    children: int | None = None,
    shared_children: int | None = None,
    partner_income: str | None = None,
    had_spouse: int | None = None,
) -> Worksheet:
    """The solidarity credit sheet for a salary and the optional answers (a left-out answer takes
    its default)."""
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D(salary)),
    ]
    for name, answer in (
        (ALONE, alone),
        (TENANT, tenant),
        (OCCUPANTS, occupants),
        (SPOUSE_ANSWER, spouse),
        (CHILDREN, children),
        (SHARED_CUSTODY_CHILDREN, shared_children),
    ):
        if answer is not None:
            given.append(Artifact(quebec_kinds().kind(name), answer))
    if had_spouse is not None:
        given.append(
            Artifact(
                quebec_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), had_spouse
            )
        )
    if partner_income is not None:
        given.append(
            Artifact(quebec_kinds().kind("ca/spouse_net_income_line_4"), D(partner_income))
        )
        given.append(
            Artifact(
                quebec_kinds().kind("ca-qc/spouse_net_income_line_275"),
                max(D(partner_income), D(0)),
            )
        )
    service = take_home_service(HEADER, FORM_PART, *PARTS)
    (worksheet,) = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )[FORM]
    return worksheet


@pytest.mark.parametrize(
    ("salary", "maximum", "credit"),
    [
        ("20000", "363.00", "363.00"),
        ("70000", "363.00", "0.00"),
        ("200000", "363.00", "0.00"),
    ],
)
def test_the_default_answers_are_the_qst_component_alone(
    take_home_service: TakeHomeService, salary: str, maximum: str, credit: str
) -> None:
    worksheet = sheet(take_home_service, salary)

    assert str(worksheet.get(SOLIDARITY_FAMILY_INCOME).value) == INCOME[salary]
    assert str(worksheet.get(SOLIDARITY_MAXIMUM_BEFORE_REDUCTION).value) == maximum
    assert str(worksheet.get(SOLIDARITY_CREDIT_AFTER_REDUCTION).value) == credit


@pytest.mark.parametrize(
    ("salary", "maximum", "credit"),
    [
        ("20000", "1281.00", "1281.00"),
        ("70000", "1281.00", "0.00"),
        ("200000", "1281.00", "0.00"),
    ],
)
def test_alone_and_a_tenant_receive_the_three_components(
    take_home_service: TakeHomeService, salary: str, maximum: str, credit: str
) -> None:
    worksheet = sheet(take_home_service, salary, alone=1, tenant=1)

    assert str(worksheet.get(SOLIDARITY_MAXIMUM_BEFORE_REDUCTION).value) == maximum
    assert str(worksheet.get(SOLIDARITY_CREDIT_AFTER_REDUCTION).value) == credit


@pytest.mark.parametrize(
    ("answers", "maximum", "credit"),
    [
        # Alone but not a tenant: 363 + 172 and no housing component.
        ({"alone": 1, "tenant": 0}, "535.00", "535.00"),
        # A tenant but not alone: 363 + 746.
        ({"alone": 0, "tenant": 1}, "1109.00", "1109.00"),
        # A tenant sharing the dwelling with two others: 363 + 906 / 3.
        ({"tenant": 1, "occupants": 3}, "665.00", "665.00"),
        # A tenant sharing the dwelling with three others: 363 + 906 / 4.
        ({"alone": 0, "tenant": 1, "occupants": 4}, "589.50", "589.50"),
    ],
)
def test_the_answers_move_the_maximum_and_the_credit_at_a_low_income(
    take_home_service: TakeHomeService, answers: dict[str, Any], maximum: str, credit: str
) -> None:
    worksheet = sheet(take_home_service, "20000", **answers)

    assert str(worksheet.get(SOLIDARITY_MAXIMUM_BEFORE_REDUCTION).value) == maximum
    assert str(worksheet.get(SOLIDARITY_CREDIT_AFTER_REDUCTION).value) == credit


def test_a_partner_and_children_move_the_family_income_the_maximum_and_the_credit(
    take_home_service: TakeHomeService,
) -> None:
    worksheet = sheet(
        take_home_service,
        "70000",
        tenant=1,
        spouse=1,
        had_spouse=1,
        children=2,
        shared_children=1,
        partner_income="5000.50",
    )

    assert str(worksheet.get(SOLIDARITY_FAMILY_INCOME).value) == "72915.50"
    assert str(worksheet.get(SOLIDARITY_MAXIMUM_BEFORE_REDUCTION).value) == "2027.00"
    assert str(worksheet.get(SOLIDARITY_CREDIT_AFTER_REDUCTION).value) == "243.77"


def test_a_spouse_who_does_not_live_with_the_filer_still_adds_the_partner_income(
    take_home_service: TakeHomeService,
) -> None:
    worksheet = sheet(take_home_service, "70000", spouse=0, had_spouse=1, partner_income="5000.50")

    assert str(worksheet.get(SOLIDARITY_FAMILY_INCOME).value) == "72915.50"


@pytest.mark.parametrize(
    ("alone", "spouse", "credit"),
    [
        # Line 40 left blank with a partner reads as yes: 363 + 363.
        (None, None, "726.00"),
        (None, 0, "363.00"),
        # Lived alone with line 40 blank: line 40 is no, 363 + 172.
        (1, None, "535.00"),
    ],
)
def test_a_partner_receives_the_spouse_amount_unless_line_40_is_no(
    take_home_service: TakeHomeService, alone: int | None, spouse: int | None, credit: str
) -> None:
    worksheet = sheet(
        take_home_service, "20000", alone=alone, spouse=spouse, had_spouse=1, partner_income="0"
    )

    assert str(worksheet.get(SOLIDARITY_CREDIT_AFTER_REDUCTION).value) == credit
