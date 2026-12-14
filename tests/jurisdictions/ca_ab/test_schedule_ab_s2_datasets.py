"""The 2025 printed figures of Schedule AB(S2) (CRA 5009-s2-25e.txt), as datasets.

Line 2: "Enter the amount from line 58360 of their Form AB428. (maximum $1,719)", claimed whole (the
`credit` kind) and checked, not capped. Line 5: "Enter the amount from line 26000 of their return
on line 5 if it is $60,000 or less. If it is more than $60,000, enter the result of the following
calculation: ... divided by 8%" (the `threshold_rate` kind). Both round half-up to the cent, the
project's choice, as the form states no rounding rule. The 2026 files are provisional and are
covered by the all-years composition test, not repeated here.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tests.jurisdictions.ca_ab.support import alberta_packages, alberta_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(alberta_packages().roots(), alberta_parameter_parsers())
MAXIMUM = "ca-ab/schedule_ab_s2_pension_income_amount_maximum"
LIMIT = "ca-ab/schedule_ab_s2_taxable_income_limit"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5009-s2/5009-s2-25e.txt"
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_line_2_maximum_is_1719() -> None:
    data = SOURCE.get(MAXIMUM, 2025, CREDIT)

    assert data.values == Credit(amount=D("1719"))
    assert data.rounding == CENT
    assert data.sources == (CRA_FORM_TEXT,)


def test_2025_line_5_limit_is_60000_and_8_percent() -> None:
    data = SOURCE.get(LIMIT, 2025, THRESHOLD_RATE)

    assert data.values == ThresholdRate(Rate(D("0.08")), D("60000"))
    assert data.rounding == CENT
    assert data.sources == (CRA_FORM_TEXT,)
