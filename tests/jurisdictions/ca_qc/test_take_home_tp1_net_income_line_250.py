"""Revenu Quebec TP-1 (2025) line 250, "Other deductions", as the Quebec take-home manifest part
wires it. Form text (TP-1.G): "If you are claiming more than one deduction, enter the total
deduction on line 250", and for the RRSP transfers on line 20800 of the federal return, "do not
take them into account on line 214. Enter them on line 250 instead." Line 250 is the transfers
that line 214 leaves out plus the other deductions the filer enters, `core/sum` rounded half-up to
the cent.

Expected figures are hand-computed from the printed lines (not a Revenu Quebec example): 5,000
contributed with 3,000 of transfers is 5,000 on line 20800, so line 214 is 2,000 and the 3,000 is
line 250.
"""

from __future__ import annotations

import pytest

from tax_engine.jurisdictions.ca.catalog.rrsp_fhsa import (
    RRSP_CONTRIBUTIONS_MARCH_TO_DECEMBER,
    RRSP_TRANSFERS,
)
from tax_engine.jurisdictions.ca_qc.catalog import TP1_LINE_250, TP1_OTHER_DEDUCTIONS_LINE_250
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.tp1_net_income_support import net_income_sheet

EXPORTS = ("ca-qc/tp1_other_deductions_line_250", "ca-qc/tp1_total_deductions_line_254")
PARTS = (
    "tp1_net_income_line_201.yaml",
    "tp1_net_income_line_248.yaml",
    "tp1_net_income_line_254_inputs.yaml",
    "tp1_net_income_line_254.yaml",
    "tp1_net_income_line_214.yaml",
    "tp1_net_income_line_215.yaml",
    "tp1_net_income_line_250.yaml",
)


@pytest.mark.parametrize(
    ("transfers", "other", "expected"),
    [
        (None, None, "0.00"),
        ("3000", None, "3000.00"),
        ("7000", None, "5000.00"),
        (None, "1000.50", "1000.50"),
        ("3000", "1000.50", "4000.50"),
    ],
)
def test_line_250_is_the_rrsp_transfers_plus_the_other_deductions(
    take_home_service: TakeHomeService,
    transfers: str | None,
    other: str | None,
    expected: str,
) -> None:
    given = [(RRSP_CONTRIBUTIONS_MARCH_TO_DECEMBER, "5000")]
    if transfers is not None:
        given.append((RRSP_TRANSFERS, transfers))
    if other is not None:
        given.append((TP1_LINE_250, other))

    value = net_income_sheet(take_home_service, "70000", EXPORTS, PARTS, *given)

    assert str(value.get(TP1_OTHER_DEDUCTIONS_LINE_250).value) == expected
