"""The Quebec return benefits: the figures of the 5005-R and TP-1 forms that are benefits, each
exported by its form so a caller can list them.

5005-R (2025) page 8: "Line 171 and line 48200: Add lines 155, 156, and 159 to 170. Total credits".
Of those, the benefits are line 159 (net EI overpayment), line 160 (refundable medical expense
supplement) and line 161 (Canada workers benefit); line 155 (tax already withheld) and line 156 (the
refundable Quebec abatement, a reduction of federal tax) are not. TP-1.D-V (2025-12) page 5 line
456: "Tax credits respecting the work premium. Complete Schedule P." The solidarity tax credit is
the return's own output (`ca-qc/solidarity_credit`) and needs no export.

The engine runs over the real Quebec 2025 manifest with the gross salary the only input, except in
the parent cases, which also answer the eligible dependant of 5005-S6 line 38100 and the designated
child of Schedule P line 50. The figures are hand-computed from the printed lines, not a CRA or
Revenu Quebec example.
"""

from __future__ import annotations

from decimal import Decimal
from functools import cache
from typing import Any

import pytest
import yaml

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_qc.catalog import (
    CWB_LINE_161,
    NET_EI_OVERPAYMENT_LINE_159,
    REFUNDABLE_MEDICAL_EXPENSE_SUPPLEMENT_LINE_160,
    REFUNDABLE_QUEBEC_ABATEMENT_LINE_156,
    SOLIDARITY_CREDIT,
    TP1_WORK_PREMIUM_TAX_CREDITS_LINE_456,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS
from tests.jurisdictions.ca_qc.support import quebec_kinds

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
SALARIES = ("20000", "70000")
SUPPLEMENT_TYPED = "250.00"


@cache
def _sheets(salary: str, supplement: str | None) -> dict[str, Worksheet]:
    """The one sheet of each form the engine computes for a salary."""
    given = (
        []
        if supplement is None
        else [Artifact(REFUNDABLE_MEDICAL_EXPENSE_SUPPLEMENT_LINE_160, D(supplement))]
    )
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(QUEBEC, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)), *given))
    )
    return {form: sheets[0] for form, sheets in worksheets.items()}


def _declaration(part: str) -> dict[str, Any]:
    declaration = yaml.safe_load((QUEBEC_PARTS / part).read_text(encoding="utf-8"))
    assert isinstance(declaration, dict)
    return declaration


def test_the_real_t1_form_declaration_exports_the_benefit_lines_159_to_161() -> None:
    declaration = _declaration("t1_tax_and_credits.yaml")

    assert declaration["form"]["name"] == "ca-qc/t1_tax_and_credits"
    assert declaration["form"]["exports"][:11] == [
        "ca-qc/credit_amounts_line_85",
        "ca-qc/credits_line_100",
        "ca-qc/non_refundable_tax_credits_line_122",
        "ca-qc/basic_federal_tax_line_130",
        "ca-qc/federal_tax_line_138",
        "ca-qc/total_payable_line_151",
        "ca-qc/refundable_quebec_abatement_line_156",
        "ca-qc/net_ei_overpayment_line_159",
        "ca-qc/refundable_medical_expense_supplement_line_160",
        "ca-qc/cwb_line_161",
        "ca-qc/refund_or_balance_owing_line_172",
    ]


LINE_456_FIGURES = {"20000": "584.02", "70000": "0.00"}


@pytest.mark.parametrize(("salary", "expected"), list(LINE_456_FIGURES.items()))
def test_tp1_line_456(salary: str, expected: str) -> None:
    sheet = _sheets(salary, None)["ca-qc/tp1_totals"]

    assert sheet.get(TP1_WORK_PREMIUM_TAX_CREDITS_LINE_456).value == D(expected)


CWB_FIGURES = {"20000": "2679.07", "70000": "0.00"}


@pytest.mark.parametrize(("salary", "expected"), list(CWB_FIGURES.items()))
def test_5005_r_line_161(salary: str, expected: str) -> None:
    sheet = _sheets(salary, None)["ca-qc/t1_tax_and_credits"]

    assert sheet.get(CWB_LINE_161).value == D(expected)


@pytest.mark.parametrize("salary", SALARIES)
def test_a_salary_only_line_159_is_zero(salary: str) -> None:
    sheet = _sheets(salary, None)["ca-qc/t1_tax_and_credits"]

    assert sheet.get(NET_EI_OVERPAYMENT_LINE_159).value == D("0.00")


def test_a_salary_only_line_160_is_blank() -> None:
    sheet = _sheets("20000", None)["ca-qc/t1_tax_and_credits"]

    assert sheet.get(REFUNDABLE_MEDICAL_EXPENSE_SUPPLEMENT_LINE_160).is_blank


def test_a_typed_line_160_is_read_back() -> None:
    sheet = _sheets("20000", SUPPLEMENT_TYPED)["ca-qc/t1_tax_and_credits"]

    assert sheet.get(REFUNDABLE_MEDICAL_EXPENSE_SUPPLEMENT_LINE_160).value == D(SUPPLEMENT_TYPED)


def test_line_156_is_the_printed_abatement_and_is_not_a_benefit() -> None:
    sheet = _sheets("20000", None)["ca-qc/t1_tax_and_credits"]

    assert sheet.get(REFUNDABLE_QUEBEC_ABATEMENT_LINE_156).value == D("23.52")


SOLIDARITY_FIGURES = {"20000": "363.00", "70000": "0.00"}


@pytest.mark.parametrize(("salary", "expected"), list(SOLIDARITY_FIGURES.items()))
def test_the_solidarity_credit_is_the_returns_own_output(salary: str, expected: str) -> None:
    sheet = _sheets(salary, None)["ca-qc/return"]

    assert sheet.get(SOLIDARITY_CREDIT).value == D(expected)


DEPENDANT = "ca-qc/cwb_eligible_dependant_line_38100"
PARENT_OF_A_CHILD = "ca/parent_of_a_child"
DESIGNATED_CHILD = "ca-qc/schedule_p_designated_child_line_50"


@cache
def _parent_sheets(salary: str, dependant: int, child: int) -> dict[str, Worksheet]:
    """The one sheet of each form for a salary and the two parent answers (each 0 or 1)."""
    answers = (
        Artifact(quebec_kinds().kind(DEPENDANT), dependant),
        Artifact(quebec_kinds().kind(PARENT_OF_A_CHILD), dependant),
        Artifact(quebec_kinds().kind(DESIGNATED_CHILD), child),
    )
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(QUEBEC, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)), *answers))
    )
    return {form: sheets[0] for form, sheets in worksheets.items()}


def _benefits(salary: str, dependant: int, child: int) -> tuple[Decimal, Decimal]:
    """The Canada workers benefit (line 161) and the work premium (line 456) of the return."""
    sheets = _parent_sheets(salary, dependant, child)
    cwb = sheets["ca-qc/t1_tax_and_credits"].get(CWB_LINE_161).value
    premium = sheets["ca-qc/tp1_totals"].get(TP1_WORK_PREMIUM_TAX_CREDITS_LINE_456).value
    return cwb, premium


# Hand-computed from the printed lines, 2025. Net income for 5005-S6 line 23 is the
# salary less the enhanced QPP deduction (1% of the salary over 3,500): 4,985.00, 14,885.00 and
# 29,735.00. Schedule P line 52 (TP-1 line 275) also takes off the work deduction (6% of the salary,
# at most 1,420): 4,685.00, 13,985.00 and 28,315.00.
#
# CWB with an eligible dependant (line 17 2,400; line 19 20%; line 21 2,044.00; line 24 14,341.56;
# line 26 20%):
# - 5,000: line 18 2,600 x 20% = 520.00 (under 2,044.00); line 25 is 0, so line 28 is 520.00.
# - 15,000: line 18 12,600 x 20% = 2,520.00, so line 22 is 2,044.00; line 25 14,885.00 - 14,341.56 =
#   543.44; line 27 108.688, so 108.69; line 28 2,044.00 - 108.69 = 1,935.31.
# - 30,000: line 22 2,044.00; line 25 29,735.00 - 14,341.56 = 15,393.44; line 27 3,078.688, so
#   3,078.69, over line 22, so line 28 is 0.00.
# Work premium with a designated child (line 66 12,620; line 70 2,400; line 74 30%; line 80 12,620;
# line 83 is 10% of line 82):
# - 5,000: line 72 2,600 x 30% = 780.00; line 52 is under 12,620, so line 83 is 0; line 84 780.00.
# - 15,000: line 72 10,220 x 30% = 3,066.00; line 82 13,985.00 - 12,620 = 1,365.00; line 83 136.50;
#   line 84 2,929.50.
# - 30,000: line 76 3,066.00; line 82 28,315.00 - 12,620 = 15,695.00; line 83 1,569.50; line 84
#   1,496.50.
PARENT_FIGURES = {
    "5000": ("520.00", "780.00"),
    "15000": ("1935.31", "2929.50"),
    "30000": ("0.00", "1496.50"),
}


@pytest.mark.parametrize(("salary", "expected"), list(PARENT_FIGURES.items()))
def test_a_parent_with_an_eligible_dependant_and_a_designated_child_gets_the_dependant_figures(
    salary: str, expected: tuple[str, str]
) -> None:
    assert _benefits(salary, 1, 1) == (D(expected[0]), D(expected[1]))


# The two answers are separate: an eligible dependant alone keeps the single work premium (11.6%:
# 1,185.52 less 136.50 = 1,049.02 at 15,000) and a designated child alone keeps the single CWB
# (37.3%: 3,812.06 less 142.99 = 3,669.07 at 15,000).
@pytest.mark.parametrize(
    ("dependant", "child", "expected"),
    [(1, 0, ("1935.31", "1049.02")), (0, 1, ("3669.07", "2929.50"))],
)
def test_each_answer_changes_only_its_own_form(
    dependant: int, child: int, expected: tuple[str, str]
) -> None:
    assert _benefits("15000", dependant, child) == (D(expected[0]), D(expected[1]))


# No answers (or both answered no) leave the single-person figures: CWB at 5,000 is 2,600 x 37.3% =
# 969.80; at 15,000 3,669.07; at 30,000 3,812.06 less 3,112.99 (20% of 15,564.95) = 699.07. Work
# premium at 5,000 is 2,600 x 11.6% = 301.60; at 15,000 1,049.02; at 30,000 1,185.52 less 1,569.50
# is below 0, so 0.00.
SINGLE_FIGURES = {
    "5000": ("969.80", "301.60"),
    "15000": ("3669.07", "1049.02"),
    "30000": ("699.07", "0.00"),
}


@pytest.mark.parametrize(("salary", "expected"), list(SINGLE_FIGURES.items()))
def test_answering_no_leaves_the_single_person_figures(
    salary: str, expected: tuple[str, str]
) -> None:
    assert _benefits(salary, 0, 0) == (D(expected[0]), D(expected[1]))
    assert _sheets(salary, None)["ca-qc/t1_tax_and_credits"].get(CWB_LINE_161).value == D(
        expected[0]
    )
