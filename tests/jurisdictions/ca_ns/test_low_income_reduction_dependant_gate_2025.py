"""The 2025 `ca-ns/low_income_reduction_dependant_gate` dataset, against Form NS428 (5003-C, 2025).

Form NS428: line 73: "Reduction for an eligible dependant claimed on line 58160 Claim $300". Only
the 300 is a printed figure; the rows are a switch giving 0 where line 16 is 0.00 and 300 where it
is a cent or more. The second row starts above 0.005, so no cent amount but 0.00 is in the first
band.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_ns.ns428_credits_support import parameter_source

D = Decimal
FAMILY = "ca-ns/low_income_reduction_dependant_gate"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5003-c/5003-c-25e.txt"


def test_2025_gate_is_0_from_0_and_300_above_half_a_cent() -> None:
    data = parameter_source().get(FAMILY, 2025, AMOUNT_BY_BAND)

    assert [(band.over, band.amount) for band in data.values.bands] == [
        (D("0"), D("0")),
        (D("0.005"), D("300")),
    ]


def test_2025_gate_rounds_half_up_to_the_cent_and_cites_the_form() -> None:
    data = parameter_source().get(FAMILY, 2025, AMOUNT_BY_BAND)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
