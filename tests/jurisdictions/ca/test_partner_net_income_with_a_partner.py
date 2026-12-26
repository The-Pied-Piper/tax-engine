"""A partner answer of yes needs the partner's net income, in every province and territory.

The T1 asks for the partner's net income "even if the amount is '0'" (CRA 5010-R page 1), so a
filer who had a spouse or common-law partner on December 31 with no partner net income given is
refused, naming the input, whichever province reads the figure (Quebec also names the spouse's
line 275, which its own forms ask for). An answer of no or none, and a
net income of 0, are not refused.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.domain.jurisdiction_code import JurisdictionCode

ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
QUEBEC_SPOUSE_LINE_275 = "ca-qc/spouse_net_income_line_275"
CODES = ["AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"]


def _compute(code: str, year: int, inputs: dict[str, int | Decimal]) -> Decimal:
    request = TakeHomeRequest(JurisdictionCode(f"CA-{code}"), year, Decimal(70000), inputs=inputs)
    return build_take_home().compute(request).take_home


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("code", CODES)
def test_a_partner_with_no_net_income_given_is_refused_naming_the_input(
    code: str, year: int
) -> None:
    with pytest.raises(
        BlankNotAllowedError, match="'spouse_net_income_line_(4|275)' was left blank"
    ):
        _compute(code, year, {ANSWER: 1})


@pytest.mark.parametrize("code", CODES)
def test_a_net_income_of_0_or_no_partner_is_not_refused(code: str) -> None:
    given: dict[str, int | Decimal] = {ANSWER: 1, PARTNER_NET_INCOME: Decimal(0)}
    if code == "QC":
        # Quebec's forms ask for the spouse's line 275 too, a figure of the spouse's own return.
        given[QUEBEC_SPOUSE_LINE_275] = Decimal(0)
    with_partner = _compute(code, 2025, given)

    assert _compute(code, 2025, {ANSWER: 0}) > 0
    assert _compute(code, 2025, {}) > 0
    assert with_partner > 0
