"""The New Brunswick low-income tax reduction for a partner or an eligible dependant, end to end.

New Brunswick, the real manifest. Form NB428 (CRA 5004-C, 5004-c-25e.txt): lines 70 to 74 have
"Column 1 You" and "Column 2 Your spouse or common-law partner", "Line 75: Add the amounts from line
74 of columns 1 and 2", lines 78 and 79 each claim $802, "Line 80: Add lines 77 to 79 (maximum
$1,604)", and the test above line 70 reads "You are single and your net income ... is less than
$48,653" or "You have an eligible dependant or spouse or common-law partner and your adjusted
family income ... is less than $75,387".

Hand-computed for 2025 at a salary of 40,000, whose net income (line 70) is 39,635.00 (the salary
less the CPP deduction of 365.00); line 67 is 1,248.06, line 82 is 21,920.00 and line 84 is 3%.
- Partner net income 0: line 75 is 39,635.00, line 80 is 802.00 + 802.00 = 1,604.00, line 83 is
  17,715.00, line 85 is 531.45, line 86 is 1,604.00 - 531.45 = 1,072.55 and line 87 is 175.51.
- No partner: line 80 is 802.00 and line 86 is 802.00 - 531.45 = 270.55 (net income under 48,653).
- Eligible dependant, no partner: line 79 is 802.00, so lines 80 to 87 are as with a partner.
- Dependant net income 13,000 at a salary of 55,000 (net income 54,485.00): the federal amount on
  line 30400 is 3,129.00, so line 79 is 802.00 although this form's line 16 is 0.00, line 83 is
  32,565.00, line 85 is 976.95, line 86 is 1,604.00 - 976.95 = 627.05 and line 87 is 3,057.13.
- Partner net income 60,000 at a salary of 30,000 (net income 29,735.00): line 75 is 89,735.00, not
  under 75,387, so line 86 is 0.00 and line 87 is the whole 1,366.31.
- Partner net income 10,000 with a UCCB repayment of 500.00 and an RDSP income repayment of 100.50
  (line 71), and a UCCB income of 200.00 and an RDSP income of 50.25 (line 73): column 2 is
  10,000.00 + 600.50 - 250.25 = 10,350.25, so line 75 is 49,985.25, line 83 is 28,065.25, line 85 is
  841.96 (3% rounded to the cent) and line 86 is 762.04.
- 2026 (provisional figures): line 78 is 818.00, line 80 is 1,636.00, line 83 is 17,277.00, line 85
  is 518.31 and line 86 is 1,117.69.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_nb.support import nb428_figure

D = Decimal
PARTNER_ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER_INCOME = "ca/spouse_net_income_line_4"
DEPENDANT_INCOME = "ca/eligible_dependant_net_income_line_4"
LINES = {
    "line_75": "ca-nb/nb428_adjusted_family_income_line_75",
    "line_78": "ca-nb/nb428_low_income_reduction_spouse_line_78",
    "line_79": "ca-nb/nb428_low_income_reduction_dependant_line_79",
    "line_80": "ca-nb/nb428_low_income_reduction_line_80",
    "line_83": "ca-nb/nb428_line_83",
    "line_85": "ca-nb/nb428_line_85",
    "line_86": "ca-nb/nb428_line_86",
    "line_87": "ca-nb/nb428_tax_line_87",
    "gate": "ca-nb/nb428_line_86_eligibility_gate",
}


def _lines(salary: str, given: dict[str, str], year: int = 2025) -> dict[str, Decimal]:
    kinds = artifact_kinds()
    typed: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    typed += [Artifact(kinds.kind(n), kinds.kind(n).value_type(v)) for n, v in given.items()]
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-NB"), year, tuple(typed))
    )
    return {key: D(nb428_figure(sheets, kinds.kind(name)).value) for key, name in LINES.items()}


def _expected(**figures: str) -> dict[str, Decimal]:
    return {key: D(value) for key, value in figures.items()}


def _lines_of(
    salary: str, given: dict[str, str], *keys: str, year: int = 2025
) -> dict[str, Decimal]:
    found = _lines(salary, given, year)
    return {key: found[key] for key in keys}


@pytest.mark.parametrize(
    ("salary", "given", "expected"),
    [
        (
            "40000",
            {PARTNER_ANSWER: "1", PARTNER_INCOME: "0"},
            _expected(
                line_75="39635.00",
                line_80="1604.00",
                line_83="17715.00",
                line_85="531.45",
                line_86="1072.55",
                line_87="175.51",
            ),
        ),
        (
            "40000",
            {},
            _expected(line_75="39635.00", line_80="802.00", line_86="270.55", line_87="1964.42"),
        ),
        (
            "40000",
            {DEPENDANT_INCOME: "0"},
            _expected(
                line_78="0.00",
                line_79="802.00",
                line_80="1604.00",
                line_86="1072.55",
                line_87="175.51",
            ),
        ),
        (
            "55000",
            {DEPENDANT_INCOME: "13000"},
            _expected(
                line_79="802.00",
                line_80="1604.00",
                line_85="976.95",
                line_86="627.05",
                line_87="3057.13",
            ),
        ),
        (
            "30000",
            {PARTNER_ANSWER: "1", PARTNER_INCOME: "60000"},
            _expected(line_75="89735.00", line_80="1604.00", line_86="0.00", line_87="1366.31"),
        ),
        (
            "40000",
            {
                PARTNER_ANSWER: "1",
                PARTNER_INCOME: "10000",
                "ca-nb/nb428_uccb_repayment_line_21300_column_2": "500",
                "ca-nb/nb428_rdsp_income_repayment_line_23200_column_2": "100.50",
                "ca-nb/nb428_uccb_income_line_11700_column_2": "200",
                "ca-nb/nb428_rdsp_income_line_12500_column_2": "50.25",
            },
            _expected(line_75="49985.25", line_83="28065.25", line_85="841.96", line_86="762.04"),
        ),
    ],
)
def test_the_partner_and_dependant_reach_lines_75_to_87(
    salary: str, given: dict[str, str], expected: dict[str, Decimal]
) -> None:
    assert _lines_of(salary, given, *expected) == expected


def test_a_partner_is_read_from_the_answer_and_a_partner_income_of_0_counts_as_nothing() -> None:
    given = {PARTNER_ANSWER: "1", PARTNER_INCOME: "0"}
    assert _lines_of("40000", given, "line_78", "line_75", "line_86") == _expected(
        line_78="802.00", line_75="39635.00", line_86="1072.55"
    )


@pytest.mark.parametrize(
    ("partner_income", "line_75", "gate"),
    [("35751.99", "75386.99", "1"), ("35752.00", "75387.00", "0"), ("35752.01", "75387.01", "0")],
)
def test_the_family_income_test_is_met_only_under_75387(
    partner_income: str, line_75: str, gate: str
) -> None:
    given = {PARTNER_ANSWER: "1", PARTNER_INCOME: partner_income}

    assert _lines_of("40000", given, "line_75", "gate") == _expected(line_75=line_75, gate=gate)


def test_a_partner_and_an_eligible_dependant_together_are_refused_on_line_79() -> None:
    given = {PARTNER_ANSWER: "1", PARTNER_INCOME: "0", DEPENDANT_INCOME: "5000"}

    # Schedule 5 refuses the dependant claim of a filer with a partner before line 79 is reached.
    with pytest.raises(InputBelowBoundError, match="eligible_dependant_claim_allowed"):
        _lines("40000", given)


def test_the_2026_figures_with_a_partner() -> None:
    given = {PARTNER_ANSWER: "1", PARTNER_INCOME: "0"}

    assert _lines_of(
        "40000", given, "line_78", "line_80", "line_83", "line_85", "line_86", year=2026
    ) == _expected(
        line_78="818.00", line_80="1636.00", line_83="17277.00", line_85="518.31", line_86="1117.69"
    )


@pytest.mark.parametrize(
    ("salary", "partner"), [("40000", True), ("70000", True), ("40000", False)]
)
def test_the_marginal_rate_is_what_a_raise_takes_with_the_reduction_phasing_out(
    salary: str, partner: bool
) -> None:
    inputs: dict[str, Decimal | int] = {PARTNER_INCOME: D(0), PARTNER_ANSWER: 1} if partner else {}
    low = build_take_home().compute(
        TakeHomeRequest(
            JurisdictionCode("CA-NB"), 2025, D(salary), include_rates=True, inputs=inputs
        )
    )
    high = build_take_home().compute(
        TakeHomeRequest(JurisdictionCode("CA-NB"), 2025, D(salary) + 1000, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    extra = (high.total_deductions - low.total_deductions) / 1000
    assert abs(extra - low.marginal_tax_rate.value) <= D("0.0001")
