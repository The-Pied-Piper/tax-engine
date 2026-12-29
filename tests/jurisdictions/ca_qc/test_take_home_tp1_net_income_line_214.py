"""Revenu Quebec TP-1 (2025) line 214, "RRSP or PRPP/VRSP deduction", as the Quebec take-home
manifest part wires it. Form text (TP-1.G): line 214 "corresponds to the RRSP or PRPP deduction
entered on line 20800 of your federal income tax return for 2025", and "If the amount on line 20800
... includes amounts deducted as transfers, do not take them into account on line 214. Enter them on
line 250 instead." Line 20800 is Schedule 7 line 20 and the transfers are its line 15, each read
as a record list of one amount (`core/record_total`); the transfers included in it are the
lesser of the two (`core/lesser_of`) and the step is `core/subtract`, rounded half-up to the
cent by `ca-qc/cent_rounding`.

The real Schedule 7 is composed beside the salary. Expected figures are hand-computed from the
printed lines (not a Revenu Quebec example): 5,000 contributed with no limit given is deducted in
full on Schedule 7 line 20; with 1,000 of transfers, line 20 is still 5,000 (line 15 of 1,000 plus
line 18 of 4,000) and line 214 is 4,000. Transfers above line 20 (7,000 against 5,000) are only
included in line 20800 up to line 20, so line 214 is 0 and never negative.
"""

from __future__ import annotations

import pytest

from tax_engine.jurisdictions.ca.catalog.rrsp_fhsa import (
    RRSP_CONTRIBUTIONS_MARCH_TO_DECEMBER,
    RRSP_TRANSFERS,
)
from tax_engine.jurisdictions.ca_qc.catalog import TP1_LINE_214
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.tp1_net_income_support import net_income_sheet

EXPORTS = ("ca-qc/tp1_line_214",)
PARTS = ("tp1_net_income_line_214.yaml",)


@pytest.mark.parametrize(
    ("transfers", "expected"),
    [(None, "5000.00"), ("1000", "4000.00"), ("5000", "0.00"), ("7000", "0.00")],
)
def test_line_214_is_line_20800_less_the_transfers(
    take_home_service: TakeHomeService, transfers: str | None, expected: str
) -> None:
    given = [(RRSP_CONTRIBUTIONS_MARCH_TO_DECEMBER, "5000")]
    if transfers is not None:
        given.append((RRSP_TRANSFERS, transfers))

    value = net_income_sheet(take_home_service, "70000", EXPORTS, PARTS, *given).get(TP1_LINE_214)

    assert str(value.value) == expected
