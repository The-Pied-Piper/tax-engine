"""5005-R (2025) line 111 and line 33099, "Medical expenses for self, spouse or common-law partner
and your dependent children under 18 years of age", as the Quebec take-home manifest wires it.

Form text: guide 5000-G (2025), line 33099, lists among the eligible expenses "premiums paid under a
provincial or territorial prescription drug plan, such as the Quebec Public Prescription Drug
Insurance Plan".

One `core/sum` of the typed expenses (excluding the premium; a blank is 0), the filer's own premium
(Schedule K line 90) and the spouse's premium payable (Schedule K, zero with no spouse on December
31), the same construction as Schedule B Part C line 36. At $70,000 (2025, single, no group plan)
line 90 is 755.00, the printed maximum, and 0.00 at $20,000; with a partner whose line 275 is
10,000.00 the spouse's premium payable is 755.00 as well. Line 113 at $70,000 is 2,080.05.
Hand-computed, not an official example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_qc.basic_personal_amount_support import FORM, HEADER, PARTS
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds

D = Decimal
PART = "t1_tax_and_credits_line_111.yaml"
TYPED = "ca-qc/medical_expenses_line_111"
OWN = "ca-qc/medical_expenses_own_premium_line_111"
SPOUSE = "ca-qc/medical_expenses_spouse_premium_line_111"
CLAIMED = "ca-qc/medical_expenses_claimed_line_111"
LINE_114 = "ca-qc/medical_expenses_over_threshold_line_114"
TITLE = (
    "Medical expenses for self, spouse or common-law partner and your dependent "
    "children under 18 years of age"
)


def _figures(
    take_home_service: TakeHomeService, salary: str, *given: Artifact[Any]
) -> tuple[str, str]:
    """Line 111 and line 114 of the federal tax and credits sheet."""
    inputs = (Artifact(EMPLOYMENT_INCOME, D(salary)), *given)
    (sheet,) = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, inputs)
    )["ca-qc/t1_tax_and_credits"]
    kinds = quebec_kinds()
    return str(sheet.get(kinds.kind(CLAIMED)).value), str(sheet.get(kinds.kind(LINE_114)).value)


def test_line_111_with_no_expenses_and_no_premium_is_zero(
    take_home_service: TakeHomeService,
) -> None:
    assert _figures(take_home_service, "20000") == ("0.00", "0.00")


def test_line_111_is_the_filers_own_premium_when_nothing_is_typed(
    take_home_service: TakeHomeService,
) -> None:
    assert _figures(take_home_service, "70000") == ("755.00", "0.00")


def test_line_111_adds_typed_expenses_and_both_spouses_premiums(
    take_home_service: TakeHomeService,
) -> None:
    # 3,000.50 + 755.00 + 755.00 = 4,510.50; less line 113, 2,080.05, is 2,430.45.
    kinds = quebec_kinds()
    given = (
        Artifact(kinds.kind(TYPED), D("3000.50")),
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D("10000")),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D("10000")),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
    )

    assert _figures(take_home_service, "70000", *given) == ("4510.50", "2430.45")


def test_the_part_is_two_record_totals_and_one_sum_with_the_typed_blank_read_as_zero() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/t1_tax_and_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Your premium under the Québec prescription drug insurance plan",
            "unit": "ca/cad",
            "consumes": {"records": "ca-qc/tp1_schedule_k.schedule_k_premium_line_90"},
            "produces": {"output": OWN},
        },
        {
            "name": "core/record_total",
            "title": "Your spouse's premium under the Québec prescription drug insurance plan",
            "unit": "ca/cad",
            "consumes": {"records": "ca-qc/tp1_schedule_k.schedule_k_spouse_premium_payable"},
            "produces": {"output": SPOUSE},
        },
        {
            "name": "core/sum",
            "title": TITLE,
            "reference": "33099",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {"parts": [TYPED, OWN, SPOUSE]},
            "blank": {TYPED: "0"},
            "produces": {"output": CLAIMED},
        },
    ]


@pytest.mark.parametrize("identifier", [OWN, SPOUSE, CLAIMED])
def test_the_kinds_are_registered_non_negative_amounts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert kind.non_negative
