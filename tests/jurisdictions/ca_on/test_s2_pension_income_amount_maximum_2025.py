"""The 2025 amount of `ca-on/s2_pension_income_amount_maximum`, checked against Schedule ON(S2)
(5006-S2, 2025).

Schedule ON(S2) line 2: "line 58360 of their Form ON428. (maximum $1,762)". The maximum is
printed, so the dataset holds it as printed, claimed whole: the `credit` kind. The 2026 figure is
pinned with the other provisional Ontario figures (`test_published_figures_2026.py`).
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca-on/s2_pension_income_amount_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-s2/5006-s2-25e.txt"


def test_2025_s2_pension_income_amount_maximum_is_1762_to_the_half_up_cent_and_cites_the_form() -> (
    None
):
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("1762"))
    assert data.tax_year == 2025
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
