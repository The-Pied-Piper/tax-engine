"""The Prince Edward Island return (2025) with the children's wellness tax credit, end to end.

Form text (CRA 5002-PC, page 5): "You can claim up to $1,000 per child for fees paid in 2025".
Form PE428 prints "Line 28 and line 58365: Children's wellness tax credit"; "Line 30: Add lines 26
to 29"; the credits go through line 48 to line 50 at the printed 9.5% and off the tax at line 97.

At $70,000 with no child line 28 is 0.00 and the return is the salary-only return (line 30
19,019.23, line 97 6,355.92, T1 line 167 13,941.56). With two children whose fees are 1,500.00 and
400.00, the claims are 1,000.00 (the maximum) and 400.00, so line 28 is 1,400.00, line 30 is
19,019.23 + 1,400.00 = 20,419.23, the credit at 9.5% is 1,400.00 x 0.095 = 133.00, and line 97 and
T1 line 167 are 133.00 lower: 6,222.92 and 13,808.56. The figures are not a CRA example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.record_list import RecordList
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
COLUMN_FORM = "ca-pe/childrens_wellness_tax_credit"
FEES_PAID = "ca-pe/childrens_wellness_tax_credit_fees_paid"
PE428 = "ca-pe/pe428"
RETURN = "ca-pe/return"
LINE_28 = "ca-pe/pe428_childrens_wellness_tax_credit_line_28"
LINE_30 = "ca-pe/pe428_credits_subtotal_line_30"
LINE_97 = "ca-pe/pe428_prince_edward_island_tax_line_97"
LINE_167 = "ca/refund_or_balance_owing"
LINE_42800 = "ca/provincial_tax_line_42800"
T1 = "ca/t1_tax_and_credits"


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _worksheets(*fees: str) -> dict[str, tuple[Worksheet, ...]]:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if fees:
        kinds = artifact_kinds()
        list_kind: Any = kinds.kind(COLUMN_FORM)
        records = [{kinds.kind(FEES_PAID): D(paid)} for paid in fees]
        given.append(Artifact(list_kind, RecordList(list_kind.fields, records)))
    return build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, tuple(given))
    )


def test_no_children_leave_line_28_at_zero_and_the_return_unchanged() -> None:
    worksheets = _worksheets()
    (pe428,) = worksheets[PE428]

    assert _figure(pe428, LINE_28) == D("0.00")
    assert _figure(pe428, LINE_30) == D("19019.23")
    assert _figure(pe428, LINE_97) == D("6355.92")
    assert _figure(worksheets[RETURN][0], LINE_167) == D("13941.56")


def test_two_children_claim_1000_and_400_which_flow_to_line_30_and_the_tax() -> None:
    worksheets = _worksheets("1500.00", "400.00")
    (pe428,) = worksheets[PE428]
    (t1,) = worksheets[T1]
    claim = D("1000.00") + D("400.00")
    credit = claim * D("0.095")

    assert _figure(pe428, LINE_28) == claim == D("1400.00")
    assert _figure(pe428, LINE_30) == D("19019.23") + claim == D("20419.23")
    assert credit == D("133.00")
    assert _figure(pe428, LINE_97) == D("6355.92") - credit == D("6222.92")
    assert _figure(t1, LINE_42800) == D("6222.92")
    assert _figure(worksheets[RETURN][0], LINE_167) == D("13941.56") - credit == D("13808.56")
