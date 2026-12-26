"""Quebec, 2025, the real manifest: a spouse's line 275 is not the figure of line 23600.

TP-1 line 275 is "Add lines 256 and 260. If the result is negative, enter 0" and Schedule B line 12,
Schedule K line 37, Schedule P line 53 and the solidarity credit's family income ask for "line 275
of your spouse's return", while Schedule 5 line 4 asks for "net income from line 23600" of the
spouse's federal return. For a spouse with a salary of $10,000 the two differ by the deduction for
workers, 6% of the salary, 600: line 23600 is 9,935 and line 275 is 9,335 (hand-computed from the
printed lines, not an official example). The filer's salary is $30,000. The federal spouse amount
reads 9,935 (16,129 less 9,935 is 6,194) and the four Quebec forms read 9,335.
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
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LINE_4 = "ca/spouse_net_income_line_4"
WORKING_INCOME = "ca-qc/cwb_spouse_working_income"
LINE_275 = "ca-qc/spouse_net_income_line_275"


def _sheets(**given: str | int) -> dict[str, Worksheet]:
    kinds = artifact_kinds()
    names = {"spouse": SPOUSE, "line_4": LINE_4, "working": WORKING_INCOME, "line_275": LINE_275}
    starting: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("30000"))]
    for name, value in given.items():
        starting.append(
            Artifact(kinds.kind(names[name]), value if isinstance(value, int) else D(value))
        )
    request = TaxCalculationRequest(QUEBEC, 2025, tuple(starting))
    return {form: sheet for form, (sheet,) in build_tax_computation().compute(request).items()}


def _value(sheets: dict[str, Worksheet], form: str, kind: str) -> str:
    return str(sheets[form].get(artifact_kinds().kind(kind)).value)


def test_a_spouse_with_a_salary_has_a_line_275_under_line_23600_on_every_quebec_form() -> None:
    sheets = _sheets(spouse=1, line_4="9935", working="10000")

    assert _value(sheets, "ca/schedule_5", "ca/spouse_amount_line_30300") == "6194.00"
    assert _value(sheets, "ca-qc/schedule_b", "ca-qc/schedule_b_spouse_net_income_line_12") == (
        "9335.00"
    )
    assert _value(sheets, "ca-qc/tp1_schedule_k", "ca-qc/schedule_k_spouse_net_income_line_37") == (
        "9335.00"
    )
    assert _value(sheets, "ca-qc/schedule_p", "ca-qc/schedule_p_spouse_net_income_line_53") == (
        "9335.00"
    )


def test_a_line_275_the_filer_gives_replaces_the_one_worked_out() -> None:
    sheets = _sheets(spouse=1, line_4="9935", working="10000", line_275="9000")

    assert _value(sheets, "ca/schedule_5", "ca/spouse_amount_line_30300") == "6194.00"
    assert _value(sheets, "ca-qc/schedule_b", "ca-qc/schedule_b_spouse_net_income_line_12") == (
        "9000.00"
    )


def test_a_partner_with_a_loss_has_a_line_275_of_0_and_the_federal_amount_keeps_the_loss() -> None:
    sheets = _sheets(spouse=1, line_4="-500")

    assert _value(sheets, "ca-qc/schedule_b", "ca-qc/schedule_b_spouse_net_income_line_12") == (
        "0.00"
    )
    assert _value(sheets, "ca-qc/schedule_p", "ca-qc/schedule_p_spouse_net_income_line_53") == (
        "0.00"
    )
    assert _value(sheets, "ca/schedule_5", "ca/spouse_amount_line_30300") == "16629.00"
