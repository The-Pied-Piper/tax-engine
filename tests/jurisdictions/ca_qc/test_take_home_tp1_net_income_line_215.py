"""Revenu Quebec TP-1 (2025) line 215, "FHSA deduction", as the Quebec take-home manifest part wires
it. Form text (TP-1.G): line 215 "corresponds to the amount deducted on line 20805 of your 2025
federal income tax return". Line 20805 is Schedule 15 line 57, read as a record list of one amount,
so the step is one `core/record_total`.

The real Schedule 15 is composed beside the salary. Expected figures are hand-computed from the
printed lines (not a Revenu Quebec example): 3,000 contributed with no history and no deduction
given is deducted in full; nothing contributed gives 0.
"""

from __future__ import annotations

import pytest

from tax_engine.jurisdictions.ca.catalog.rrsp_fhsa import FHSA_CONTRIBUTIONS_IN_2025
from tax_engine.jurisdictions.ca_qc.catalog import TP1_LINE_215
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.tp1_net_income_support import net_income_sheet

EXPORTS = ("ca-qc/tp1_line_215",)
PARTS = ("tp1_net_income_line_215.yaml",)


@pytest.mark.parametrize(("contributions", "expected"), [("3000", "3000.00"), (None, "0.00")])
def test_line_215_is_line_20805(
    take_home_service: TakeHomeService, contributions: str | None, expected: str
) -> None:
    given = [] if contributions is None else [(FHSA_CONTRIBUTIONS_IN_2025, contributions)]

    value = net_income_sheet(take_home_service, "70000", EXPORTS, PARTS, *given).get(TP1_LINE_215)

    assert str(value.value) == expected
