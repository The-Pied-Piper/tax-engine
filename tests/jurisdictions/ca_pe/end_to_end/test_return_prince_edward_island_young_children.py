"""The Prince Edward Island return (2025) with the amount for young children, end to end.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 18 and line 58230: Amount for young children
(complete the chart at the end of page 2) Line 58229: Number of months multiplied by $100 = ^",
"Line 19: Add lines 9, 10, 13, and 16 to 18."; chart "Details of amount for young children" with the
date of birth (Year/Month/Day), the "Number of eligible months" and "Enter the total number of
months on line 58229 of page 1."; guide 5002-pc-25e.txt line 58230: "The child was less than 6
years of age on the first day of the month".

At $70,000 with no child, line 18 is 0.00, line 19 is 14,650.00, line 25 is 19,019.23 and line 97
is 6,355.92 (the figures of the spouse amount return). With two children, one born 15 June 2025
(1 July to 1 December: 6 months) and one born 31 January 2025 (1 February to 1 December: 11
months), line 58229 is 17, line 18 is 17 x $100 = 1,700.00, line 19 is 14,650.00 + 1,700.00 =
16,350.00 and line 25 grows by the same 1,700.00 to 20,719.23. The credits grow by 1,700.00 x 9.5% =
161.50, so line 97 is 6,355.92 - 161.50 = 6,194.42. The figures are not a CRA example.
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
PE428 = "ca-pe/pe428"
LINE_58229 = "ca-pe/pe428_young_children_months_line_58229"
LINE_18 = "ca-pe/pe428_young_children_amount_line_18"
LINE_19 = "ca-pe/pe428_credits_subtotal_line_19"
LINE_25 = "ca-pe/pe428_credits_subtotal_line_25"
LINE_97 = "ca-pe/pe428_prince_edward_island_tax_line_97"


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _pe428(*born: tuple[int, int, int], partner_net_income: str | None = None) -> Worksheet:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner_net_income is not None:
        kinds = artifact_kinds()
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
        given.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner_net_income)))
    if born:
        kinds = artifact_kinds()
        list_kind: Any = kinds.kind("ca/children")
        fields = [kinds.kind(f"ca/child_birth_{part}") for part in ("year", "month", "day")]
        records = [dict(zip(fields, date, strict=True)) for date in born]
        given.append(Artifact(list_kind, RecordList(list_kind.fields, records)))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, tuple(given))
    )
    (pe428,) = worksheets[PE428]
    return pe428


def test_no_children_leave_line_18_at_zero_and_the_return_unchanged() -> None:
    pe428 = _pe428()

    assert _figure(pe428, LINE_58229) == D("0")
    assert _figure(pe428, LINE_18) == D("0.00")
    assert _figure(pe428, LINE_19) == D("14650.00")
    assert _figure(pe428, LINE_25) == D("19019.23")
    assert _figure(pe428, LINE_97) == D("6355.92")


def test_two_children_claim_17_months_which_flow_to_line_19_and_the_tax() -> None:
    pe428 = _pe428((2025, 6, 15), (2025, 1, 31))
    credit = D("1700.00") * D("0.095")

    assert _figure(pe428, LINE_58229) == 6 + 11 == D("17")
    assert _figure(pe428, LINE_18) == D("1700.00")
    assert _figure(pe428, LINE_19) == D("14650.00") + D("1700.00") == D("16350.00")
    assert _figure(pe428, LINE_25) == D("19019.23") + D("1700.00") == D("20719.23")
    assert credit == D("161.500")
    assert _figure(pe428, LINE_97) == D("6355.92") - D("161.50") == D("6194.42")


def test_only_the_partner_with_the_lower_net_income_claims_the_young_children_amount() -> None:
    born = (2025, 6, 15)
    # A partner with no net income is the lower: the filer's line 18 is 0.00. A partner at 90,000
    # is the higher: the filer claims 6 months, 600.00, which takes 600.00 x 9.5% = 57.00 off the
    # tax.
    lower = _pe428(born, partner_net_income="0")
    higher = _pe428(born, partner_net_income="90000")
    no_child = _pe428(partner_net_income="90000")

    assert _figure(lower, LINE_58229) == D("0")
    assert _figure(lower, LINE_18) == D("0.00")
    assert _figure(higher, LINE_58229) == D("6")
    assert _figure(higher, LINE_18) == D("600.00")
    assert _figure(no_child, LINE_97) - _figure(higher, LINE_97) == D("57.00")
