"""Schedule 6 lines 21, 24, 26, 27 and 28 for a filer with an eligible spouse or an eligible
dependant: the real manifests composed end to end, the salary and the two optional yes or no answers
(a spouse or common-law partner on 31 December, a parent of a child) the only inputs.

Schedule 6 (CRA 5000-S6, Alberta 5009-S6, Nunavut 5014-S6): line 21 "If you had an eligible
spouse or an eligible dependant, enter $2,813. If not, enter $1,633.";
line 24 "... enter $30,639. If not, enter $26,855."; line 26 "Rate 15%" (Nunavut: "If you had an
eligible spouse or an eligible dependant, enter 8%. If not, enter 4%."). Either answer is enough,
and the filer with neither takes the "If not" figures. The 2026 figures are provisional (the 2026
forms are not yet published).
Spouse columns are not inputs, so the family figures apply as if the spouse had no income.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import (
    CWB_BENEFIT_LINE_28,
    CWB_MAXIMUM,
    CWB_REDUCTION_LINE_27,
    CWB_REDUCTION_RATE_LINE_26,
    CWB_REDUCTION_THRESHOLD,
)
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)

D = Decimal

# (jurisdiction, tax year): the figures for no eligible spouse or dependant, then for one.
# Each is line 21, line 24, line 26.
FIGURES = {
    ("CA-ON", 2025): ((D("1633"), D("26855"), D("0.15")), (D("2813"), D("30639"), D("0.15"))),
    ("CA-ON", 2026): ((D("1665"), D("27392"), D("0.15")), (D("2869"), D("31251"), D("0.15"))),
    ("CA-AB", 2025): ((D("1750"), D("26159"), D("0.15")), (D("2619"), D("32772"), D("0.15"))),
    ("CA-AB", 2026): ((D("1785"), D("26682"), D("0.15")), (D("2671"), D("33427"), D("0.15"))),
    ("CA-NU", 2025): ((D("1621"), D("26832"), D("0.04")), (D("2435"), D("36927"), D("0.08"))),
    ("CA-NU", 2026): ((D("1621"), D("26832"), D("0.04")), (D("2435"), D("36927"), D("0.08"))),
}


def _sheet(code: str, year: int, salary: str, spouse: int | None, parent: int | None) -> Any:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if spouse is not None:
        artifacts.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
    if parent is not None:
        artifacts.append(Artifact(PARENT_OF_A_CHILD, parent))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode(code), year, tuple(artifacts))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet


@pytest.mark.parametrize(("code", "year"), list(FIGURES))
@pytest.mark.parametrize(
    ("spouse", "parent", "family"),
    [(None, None, False), (0, 0, False), (1, None, True), (None, 1, True), (1, 1, True)],
)
def test_lines_21_24_and_26_follow_the_spouse_and_parent_answers(
    code: str, year: int, spouse: int | None, parent: int | None, family: bool
) -> None:
    sheet = _sheet(code, year, "20000", spouse, parent)
    line_21, line_24, line_26 = FIGURES[(code, year)][1 if family else 0]

    assert sheet.get(CWB_MAXIMUM).value == line_21
    assert sheet.get(CWB_REDUCTION_THRESHOLD).value == line_24
    assert sheet.get(CWB_REDUCTION_RATE_LINE_26).value == line_26


@pytest.mark.parametrize(
    ("code", "year", "spouse", "line_27", "line_28"),
    [
        # Net income 39,635.00. Federal 2025: (39,635 - 26,855) x 15% = 1,917.00 takes all of 1,633.
        ("CA-ON", 2025, 0, D("1917.00"), D("0.00")),
        # With a spouse: (39,635 - 30,639) x 15% = 1,349.40; 2,813 - 1,349.40 = 1,463.60.
        ("CA-ON", 2025, 1, D("1349.40"), D("1463.60")),
        # Alberta 2025: (39,635 - 32,772) x 15% = 1,029.45; 2,619 - 1,029.45 = 1,589.55.
        ("CA-AB", 2025, 1, D("1029.45"), D("1589.55")),
        # Nunavut 2025: (39,635 - 36,927) x 8% = 216.64; 2,435 - 216.64 = 2,218.36.
        ("CA-NU", 2025, 1, D("216.64"), D("2218.36")),
        # Nunavut 2025 without: (39,635 - 26,832) x 4% = 512.12; 1,621 - 512.12 = 1,108.88.
        ("CA-NU", 2025, 0, D("512.12"), D("1108.88")),
    ],
)
def test_the_reduction_and_the_benefit_use_the_family_threshold_and_rate(
    code: str, year: int, spouse: int, line_27: Decimal, line_28: Decimal
) -> None:
    sheet = _sheet(code, year, "40000", spouse, None)

    assert sheet.get(CWB_REDUCTION_LINE_27).value == line_27
    assert sheet.get(CWB_BENEFIT_LINE_28).value == line_28
