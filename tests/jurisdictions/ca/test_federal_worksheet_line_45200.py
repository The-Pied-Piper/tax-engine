"""The Federal Worksheet "Line 45200 - Refundable medical expense supplement" (5000-D1, 2025), from
the take-home request, over the real manifests.

Form text (5000-D1-25E, read from the cra-docs copy): lines 1 to 16 and the conditions above the
table. The figures are hand-computed from the printed lines (not a CRA example). For a salary of
10,000 the only deduction is the enhanced CPP of 65.00 (1% of 10,000 less 3,500), so line 23600 is
9,935.00; the T1 medical claim of 5,000 is 5,000 less 3% of that (298.05), 4,701.95, and line 13 is
a quarter of it, 1,175.49 after rounding half-up to the cent.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode

D = Decimal
INPUT = dict[str, Decimal | int]
MEDICAL: INPUT = {"ca/medical_expenses": D(5000), "ca/birth_year": 1980}

# jurisdiction, year, salary, answers, line 45200
CASES: list[tuple[str, int, str, INPUT, str]] = [
    # Line 8 is 0 below the threshold, so line 16 is line 14, which is line 13 under the maximum.
    ("CA-BC", 2026, "10000", MEDICAL, "1175.49"),
    ("CA-ON", 2025, "10000", MEDICAL, "1175.49"),
    # Line 13 (2,202.74) is capped at 1,534 by line 14; line 6 of 39,635.00 less 33,960 is 5,675.00
    # on line 8, 283.75 on line 15, so line 16 is 1,534.00 less 283.75.
    ("CA-BC", 2026, "40000", {**MEDICAL, "ca/medical_expenses": D(10000)}, "1250.25"),
    # A partner with a net income of 40,000: line 6 is 49,935.00, line 8 is 15,975.00, line 15 is
    # 798.75, so line 16 is 1,175.49 less 798.75.
    (
        "CA-BC",
        2026,
        "10000",
        {
            **MEDICAL,
            "ca/spouse_or_common_law_partner_on_december_31": 1,
            "ca/spouse_net_income_line_4": D(40000),
        },
        "376.74",
    ),
    # No medical expenses: lines 10 to 16 are 0.
    ("CA-BC", 2026, "10000", {"ca/birth_year": 1980}, "0.00"),
    # A salary of 4,000 is under the minimum working income of 4,478 for 2026.
    ("CA-BC", 2026, "4000", MEDICAL, "0.00"),
    # Born 2010, so under 18 at the end of 2026.
    ("CA-BC", 2026, "10000", {**MEDICAL, "ca/birth_year": 2010}, "0.00"),
    # Not resident throughout the year, the answer Schedule 6 asks.
    (
        "CA-BC",
        2026,
        "10000",
        {**MEDICAL, "ca/cwb_filer_not_resident_throughout_year": 1},
        "0.00",
    ),
]
IDS = [
    "bc-2026",
    "on-2025",
    "capped-and-reduced",
    "partner",
    "no-claim",
    "under-minimum",
    "under-18",
    "not-resident",
]


@pytest.mark.parametrize(("code", "year", "salary", "given", "expected"), CASES, ids=IDS)
def test_line_45200_is_listed_as_a_return_benefit(
    code: str, year: int, salary: str, given: INPUT, expected: str
) -> None:
    got = build_take_home().compute(
        TakeHomeRequest(JurisdictionCode(code), year, D(salary), inputs=given)
    )

    (benefit,) = [b for b in got.return_benefits if b.reference == "45200"]
    assert benefit.title == "Refundable medical expense supplement"
    assert benefit.amount == D(expected)
    assert benefit.unit.name == "ca/cad"


def test_line_45200_does_not_change_the_take_home() -> None:
    service = build_take_home()
    base = service.compute(TakeHomeRequest(JurisdictionCode("CA-BC"), 2026, D(10000)))

    claimed = service.compute(
        TakeHomeRequest(JurisdictionCode("CA-BC"), 2026, D(10000), inputs=MEDICAL)
    )

    assert claimed.take_home == base.take_home
