"""The partner's net income on the Quebec return, end to end: the federal spouse amount of 5005-R
line 80 (Schedule 5) and the family income of Revenu Quebec's Schedule B (lines 12 and 14).

Quebec, 2025, the real manifest. Schedule 5 (5000-S5) is the shared federal form: line 1 is the
basic personal amount (5005-R line 30000), line 3 is line 1, line 4 is the partner's net income and
line 5 is line 3 less line 4, not below 0. 5005-R line 80 is line 5 and line 85 adds it to lines
78 and 79. A blank line 4 is no claim. The same partner net income is Schedule B line 12 (one
question, one answer), and line 14 adds it to line 10.

Hand-computed. A $70,000 salary has a net income of 69,335.00, below the threshold, so the basic
personal amount is 16,129.00. Partner net income 0: line 5 is 16,129.00 and line 85 is 32,258.00.
The T1 credits (line 122) go from 14.5% x (16,129.00 + 6,268.45) = 3,247.63 to 14.5% x (32,258.00 +
6,268.45) = 5,586.34 (5,586.335 rounded half-up), so the federal tax and the total payable fall from
10,771.18 - 3,247.63 = 7,523.55 to 10,771.18 - 5,586.34 = 5,184.84. Partner net income 10,000:
line 5 is 6,129.00 and the credits 14.5% x (22,258.00 + 6,268.45) = 4,136.34, so 6,634.84. A partner
net income of 20,000 is above the basic personal amount, so line 5 is 0.00 and nothing moves.

Schedule B. Line 10 is line 275, 67,915.00 at $70,000 and 43,580.00 at $45,000. Line 14 is line 10
plus the partner's net income, so at $45,000 line 18 (line 14 less 42,090.00) is 1,490.00 with no
partner and 11,490.00 with a partner of 10,000.00. For a filer born in 1950 the age amount is
3,906.00 (line 22) and line 31 is 18.75% of line 18: 279.38, so line 32 is 3,626.62 with no
partner, and 2,154.38, so 1,751.62 with a partner of 10,000.00; with a partner of 20,000.00 line 31
is 4,029.38, more than 3,906.00, and line 32 is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.registrations import artifact_kinds

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
PARTNER = "ca/spouse_net_income_line_4"


def _sheets(
    salary: str, partner: str | None, birth_year: int | None = None
) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
    if birth_year is not None:
        given.append(Artifact(BIRTH_YEAR, birth_year))
    return build_tax_computation().compute(TaxCalculationRequest(QUEBEC, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("partner", "line_80", "line_85", "total_payable"),
    [
        ("0", "16129.00", "32258.00", "5184.84"),
        ("10000", "6129.00", "22258.00", "6634.84"),
        ("20000", "0.00", "16129.00", "7523.55"),
        (None, "0.00", "16129.00", "7523.55"),
    ],
)
def test_the_partner_amount_reaches_5005_r_line_85_and_the_federal_total_payable(
    partner: str | None, line_80: str, line_85: str, total_payable: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", partner)
    (t1,) = sheets["ca-qc/t1_tax_and_credits"]

    assert t1.get(kinds.kind("ca-qc/spouse_amount_line_80")).value == D(line_80)
    assert t1.get(kinds.kind("ca-qc/credit_amounts_line_85")).value == D(line_85)
    assert t1.get(kinds.kind("ca-qc/total_payable_line_151")).value == D(total_payable)


def test_a_partner_net_income_that_is_a_loss_is_added_to_the_basic_personal_amount() -> None:
    kinds = artifact_kinds()
    (schedule_5,) = _sheets("70000", "-500")["ca/schedule_5"]

    assert schedule_5.get(kinds.kind("ca/spouse_amount_line_30300")).value == D("16629.00")


@pytest.mark.parametrize(
    ("partner", "line_14", "line_18", "line_32"),
    [
        (None, "43580.00", "1490.00", "3626.62"),
        ("0", "43580.00", "1490.00", "3626.62"),
        ("10000", "53580.00", "11490.00", "1751.62"),
        ("20000", "63580.00", "21490.00", "0.00"),
    ],
)
def test_the_partner_net_income_is_added_to_the_family_income_of_schedule_b(
    partner: str | None, line_14: str, line_18: str, line_32: str
) -> None:
    kinds = artifact_kinds()
    (schedule_b,) = _sheets("45000", partner, birth_year=1950)["ca-qc/schedule_b"]

    assert schedule_b.get(kinds.kind("ca-qc/schedule_b_line_10")).value == D("43580.00")
    assert schedule_b.get(kinds.kind("ca-qc/schedule_b_line_14")).value == D(line_14)
    assert schedule_b.get(kinds.kind("ca-qc/schedule_b_line_18")).value == D(line_18)
    assert schedule_b.get(kinds.kind("ca-qc/schedule_b_line_32")).value == D(line_32)
