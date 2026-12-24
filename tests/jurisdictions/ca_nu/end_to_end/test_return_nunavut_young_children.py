"""The Nunavut return (2025) with the amount for young children, end to end.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 18 and line 58230: Amount for young children less
than 6 years of age (complete the chart on the last page) Line 63710: Number of children multiplied
by $1,200 =", "Line 19: Add lines 9, 10, 13, and 16 to 18."; chart "Details of amount for young
children" with the date of birth (Year/Month/Day); guide 5014-pc-25e.txt line 58230: "You can claim
$1,200 for each child if ... The child was less than 6 years of age at any time in 2025".

At $70,000 with no child, line 18 is 0.00, line 19 is 19,274.00, line 66 is 1,704.41 and the total
payable is 7,643.90. Three children are listed: born 15 June 2025 and 2 January 2019 (5 on 1 January
2025) count, born 1 January 2019 is already 6 on 1 January 2025 and does not. Line 63710 is 2,
line 18 is 2 x $1,200 = 2,400.00 and line 19 is 19,274.00 + 2,400.00 = 21,674.00. The credits at
the printed 4% take 2,400.00 x 4% = 96.00 off the Nunavut tax, so line 66 is 1,704.41 - 96.00 =
1,608.41 and the total payable 7,643.90 - 96.00 = 7,547.90. The figures are not a CRA example. The
take-home request carries numbers only, so the average and marginal rate with children wait for the
frontend list.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.record_list import RecordList
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")


def _sheets(
    *born: tuple[int, int, int], partner_net_income: str | None = None
) -> dict[str, Worksheet]:
    kinds = artifact_kinds()
    given: list[Artifact] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]  # type: ignore[type-arg]
    if partner_net_income is not None:
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
        given.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner_net_income)))
    if born:
        list_kind = kinds.kind("ca/children")
        fields = [kinds.kind(f"ca/child_birth_{part}") for part in ("year", "month", "day")]
        records = [dict(zip(fields, date, strict=True)) for date in born]
        given.append(Artifact(list_kind, RecordList(list_kind.fields, records)))  # type: ignore[attr-defined]
    worksheets = build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(given)))
    return {name: sheets[0] for name, sheets in worksheets.items() if sheets}


def _figures(
    *born: tuple[int, int, int], partner_net_income: str | None = None
) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal]:
    kinds = artifact_kinds()
    sheets = _sheets(*born, partner_net_income=partner_net_income)

    def get(form: str, name: str) -> Decimal:
        return Decimal(sheets[form].get(kinds.kind(name)).value)

    return (
        get("ca-nu/nu428_credits", "ca-nu/nu428_young_children_number_line_63710"),
        get("ca-nu/nu428_credits", "ca-nu/nu428_young_children_amount_line_18"),
        get("ca-nu/nu428_credits", "ca-nu/nu428_credits_subtotal_line_19"),
        get("ca-nu/nu428", "ca-nu/nu428_nunavut_tax_line_66"),
        get("ca/t1_tax_and_credits", "ca/total_payable"),
    )


def test_no_children_leave_line_18_at_zero_and_the_return_unchanged() -> None:
    assert _figures() == (D("0"), D("0.00"), D("19274.00"), D("1704.41"), D("7643.90"))


def test_two_children_who_count_claim_2400_which_flows_to_line_19_and_the_tax() -> None:
    figures = _figures((2025, 6, 15), (2019, 1, 2), (2019, 1, 1))

    assert figures == (D("2"), D("2400.00"), D("21674.00"), D("1608.41"), D("7547.90"))
    assert D("2400.00") * D("0.04") == D("96.0000")


def test_only_the_partner_with_the_lower_net_income_claims_the_young_children_amount() -> None:
    born = (2025, 6, 15)
    # A partner with no net income is the lower: no child counts and line 18 is 0.00. A partner at
    # 90,000 is the higher: the filer claims the child, 1,200.00, which takes 1,200.00 x 4% = 48.00
    # off the Nunavut tax.
    lower = _figures(born, partner_net_income="0")
    higher = _figures(born, partner_net_income="90000")
    no_child = _figures(partner_net_income="90000")

    assert lower[:2] == (D("0"), D("0.00"))
    assert higher[:2] == (D("1"), D("1200.00"))
    assert no_child[3] - higher[3] == D("48.00")
