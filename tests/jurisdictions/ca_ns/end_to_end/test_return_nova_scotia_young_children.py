"""The Nova Scotia return (2025) with the amount for young children, end to end.

Form text (Form NS428, CRA 5003-C): "Line 18 and line 58230: Amount for young children (complete the
chart on the last page of this form) Line 58229: Number of months multiplied by $100 =", "Line 19:
Add lines 9 to 18."; chart "Details of amount for young children" with the date of birth
(Year/Month/Day), the "Number of eligible months" and "Enter the total number of months on line
58229 of page 1."; guide 5003-PC line 58230: "$100 per month for each child if ... The child was
less than 6 years of age and living with you on the first day of the month".

At $70,000 with no child, line 18 is 0.00, line 19 is 11,744.00 and line 99 is 7,213.10. With two
children, one born 15 June 2025 (1 July to 1 December: 6 months) and one born 31 January 2025
(1 February to 1 December: 11 months), line 58229 is 17, line 18 is 17 x $100 = 1,700.00 and line 19
is 11,744.00 + 1,700.00 = 13,444.00. Line 46 grows by the same 1,700.00 and line 48 by its 8.79%,
1,700.00 x 0.0879 = 149.43, so line 99 is 7,213.10 - 149.43 = 7,063.67. The figures are not a CRA
example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import ValidationError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.record_list import RecordList
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
NS428 = "ca-ns/ns428"
LINE_58229 = "ca-ns/ns428_young_children_months_line_58229"
LINE_18 = "ca-ns/ns428_young_children_amount_line_18"
LINE_19 = "ca-ns/ns428_credits_subtotal_line_19"
LINE_99 = "ca-ns/ns428_nova_scotia_tax_line_99"


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _ns428(*born: tuple[int, int, int], partner_net_income: str | None = None) -> Worksheet:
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
        TaxCalculationRequest(JurisdictionCode("CA-NS"), 2025, tuple(given))
    )
    (ns428,) = worksheets[NS428]
    return ns428


def test_no_children_leave_line_18_at_zero_and_the_return_unchanged() -> None:
    ns428 = _ns428()

    assert _figure(ns428, LINE_58229) == D("0")
    assert _figure(ns428, LINE_18) == D("0.00")
    assert _figure(ns428, LINE_19) == D("11744.00")
    assert _figure(ns428, LINE_99) == D("7213.10")


def test_two_children_claim_17_months_which_flow_to_line_19_and_the_tax() -> None:
    ns428 = _ns428((2025, 6, 15), (2025, 1, 31))
    months = 6 + 11
    credit = D("1700.00") * D("0.0879")

    assert _figure(ns428, LINE_58229) == months == D("17")
    assert _figure(ns428, LINE_18) == D("1700.00")
    assert _figure(ns428, LINE_19) == D("11744.00") + D("1700.00") == D("13444.00")
    assert credit.quantize(D("0.01")) == D("149.43")
    assert _figure(ns428, LINE_99) == D("7213.10") - D("149.43") == D("7063.67")


def test_only_the_partner_with_the_lower_net_income_claims_the_young_children_amount() -> None:
    born = (2025, 6, 15)
    # A partner with no net income is the lower: the filer's line 18 is 0.00 and the tax is the
    # tax with no child. A partner at 90,000 is the higher: the filer claims 6 months, 600.00.
    lower = _ns428(born, partner_net_income="0")
    higher = _ns428(born, partner_net_income="90000")
    no_child = _ns428(partner_net_income="90000")

    assert _figure(lower, LINE_58229) == D("0")
    assert _figure(lower, LINE_18) == D("0.00")
    assert _figure(higher, LINE_58229) == D("6")
    assert _figure(higher, LINE_18) == D("600.00")
    assert _figure(no_child, LINE_99) - _figure(higher, LINE_99) == D("52.74")  # 600.00 x 8.79%


def test_an_invalid_date_of_birth_stops_the_return() -> None:
    with pytest.raises(
        ValidationError, match="ca/child_birth_month 13 is not a month from 1 to 12"
    ):
        _ns428((2021, 13, 15))
