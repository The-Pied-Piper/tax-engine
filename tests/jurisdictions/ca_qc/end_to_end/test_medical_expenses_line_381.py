"""The Quebec prescription drug insurance premium as a medical expense, end to end (2027 return, the
real manifest): TP-1 line 381 is Schedule B Part C line 40, no longer an amount the filer types.

Form text (Revenu Quebec TP-1.D.B-V (2025-12), Schedule B, Part C, page 2): "Medical expenses (see
line 381 in the guide) 36"; "Family income (amount from line 14) 37";
"Multiply line 37 by 3%. = 39";
"Subtract line 39 from line 36. If the result is negative, enter 0. Carry this amount to line 381 of
your return. Medical expenses = 40". Guide TP-1.G-V (2025-12), page 50, line 381: "you can enter
any part of your or your spouse's medical expenses that is more than 3% of your income (line 275).
If you had a spouse on December 31, 2025 ..., add the amount on line 275 of your spouse's return to
your income", and the eligible expenses include "the premium payable under the Québec prescription
drug insurance plan for 2025"; page 62, line 447: "The maximum premium for 2025 is $755 (per spouse,
in the case of a couple)"; Schedule K (TP-1.D.K-V (2025-12)) line 90 is the filer's premium and
lines 91 to 97 the spouse's. The 2027 forms are not published; the 2027 maximum premium is 789.00
(the July 2026 RAMQ maximum the 2027 datasets carry, provisional). TP-1 line 389 is line 388 x 20%.

Hand-computed at 2027 (every figure but the ones marked "run" is a printed-line figure):

- Salary 50,000, partner with a line 275 of 0. Schedule B line 10 is line 275, 48,040.00 (run: line
  201 is 1,495.00, line 248 is 465.00 and 50,000.00 - 1,495.00 - 465.00 = 48,040.00), so line 14 and
  line 37 are 48,040.00 and line 39 is 48,040.00 x 3% = 1,441.20. Schedule K line 90 is the
  maximum, 789.00 (run; line 48 is 15,800.00, far above the amount at which the printed table
  reaches 789.00), and the spouse's premium payable is 789.00, so line 36 is 789.00 + 789.00 =
  1,578.00, and line 40 = line 381 = 1,578.00 - 1,441.20 = 136.80. Line 388 is 136.80 and line 389
  is 136.80 x 20% = 27.36. Line 377.1 is the basic personal amount 19,549.00 x 14% = 2,736.86 and
  line 399 adds line 389: 2,764.22. Line 413 falls from line 401 less 2,736.86 by 27.36 (run:
  line 401 is 6,725.60, line 413 3,961.38 against 3,988.74 without the claim).
- Salary 70,000, single filer (no spouse premium): line 275 is 67,840.00 (run), line 39 is 2,035.20,
  and line 36 is the filer's premium alone, 789.00, so line 40 and line 381 are 0.00, and the
  Quebec tax is line 401 less 2,736.86.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
PART_C = "ca-qc/schedule_b_part_c"
CREDITS = "ca-qc/tp1_credits"
TAX = "ca-qc/tp1_tax"


def _sheets(salary: str, partner_line_275: str | None) -> dict[str, Worksheet]:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner_line_275 is not None:
        given.extend(
            [
                Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner_line_275)),
                Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D(partner_line_275)),
                Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
            ]
        )
    result = build_tax_computation().compute(TaxCalculationRequest(QUEBEC, 2027, tuple(given)))
    return {form: sheet for form, (sheet,) in result.items()}


def _lines(sheets: dict[str, Worksheet], *lines: tuple[str, str]) -> dict[str, str]:
    """The figure of each (form, kind) as text, by kind."""
    kinds = artifact_kinds()
    return {kind: str(sheets[form].get(kinds.kind(kind)).value) for form, kind in lines}


def test_a_partner_with_no_income_and_two_premiums_give_a_medical_claim_on_line_381() -> None:
    sheets = _sheets("50000", "0")

    assert _lines(
        sheets,
        (PART_C, "ca-qc/schedule_b_line_36"),
        (PART_C, "ca-qc/schedule_b_line_37"),
        (PART_C, "ca-qc/schedule_b_line_39"),
        (PART_C, "ca-qc/schedule_b_line_40"),
        (CREDITS, "ca-qc/tp1_line_381"),
        (CREDITS, "ca-qc/tp1_line_388"),
        (CREDITS, "ca-qc/tp1_line_389"),
        (CREDITS, "ca-qc/tp1_non_refundable_tax_credits_line_399"),
    ) == {
        "ca-qc/schedule_b_line_36": "1578.00",
        "ca-qc/schedule_b_line_37": "48040.00",
        "ca-qc/schedule_b_line_39": "1441.20",
        "ca-qc/schedule_b_line_40": "136.80",
        "ca-qc/tp1_line_381": "136.80",
        "ca-qc/tp1_line_388": "136.80",
        "ca-qc/tp1_line_389": "27.36",
        "ca-qc/tp1_non_refundable_tax_credits_line_399": "2764.22",
    }


def test_the_quebec_tax_is_lower_by_the_credit_on_the_claim() -> None:
    tax = _lines(
        _sheets("50000", "0"),
        (TAX, "ca-qc/tp1_income_tax_on_taxable_income_line_401"),
        (TAX, "ca-qc/tp1_line_413"),
    )
    line_401 = D(tax["ca-qc/tp1_income_tax_on_taxable_income_line_401"])
    line_413 = D(tax["ca-qc/tp1_line_413"])
    without_the_claim = line_401 - D("2736.86")

    assert line_413 < without_the_claim
    assert without_the_claim - line_413 == D("27.36")


def test_a_single_salary_only_filer_at_70000_has_no_claim_and_the_tax_is_unchanged() -> None:
    sheets = _sheets("70000", None)
    tax = _lines(
        sheets,
        (TAX, "ca-qc/tp1_income_tax_on_taxable_income_line_401"),
        (TAX, "ca-qc/tp1_line_413"),
    )

    assert _lines(
        sheets,
        (PART_C, "ca-qc/schedule_b_line_36"),
        (PART_C, "ca-qc/schedule_b_line_39"),
        (PART_C, "ca-qc/schedule_b_line_40"),
        (CREDITS, "ca-qc/tp1_line_381"),
    ) == {
        "ca-qc/schedule_b_line_36": "789.00",
        "ca-qc/schedule_b_line_39": "2035.20",
        "ca-qc/schedule_b_line_40": "0.00",
        "ca-qc/tp1_line_381": "0.00",
    }
    assert D(tax["ca-qc/tp1_line_413"]) == (
        D(tax["ca-qc/tp1_income_tax_on_taxable_income_line_401"]) - D("2736.86")
    )
