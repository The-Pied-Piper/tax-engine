"""The 2025 figure of `ca-nu/cwb_reduction_rate`, checked against Schedule 6 (5014-S6, 2025, Nunavut
edition).

CRA 5014-S6 (2025), "Line 26: Rate: If you had an eligible spouse or an eligible dependant, enter
8%. If not, enter 4%." The filer takes the branch for no eligible spouse and no eligible dependant
where the line prints one, so the dataset holds 0.04.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nu.support import nunavut_packages, nunavut_parameter_parsers

D = Decimal
# Nunavut is not in `registrations.JURISDICTIONS` yet, so the source is built over its own packages.
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
FAMILY = "ca-nu/cwb_reduction_rate"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-s6/5014-s6-25e.txt"


def test_2025_cwb_reduction_rate_is_0_04() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.04"))


def test_2025_cwb_reduction_rate_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_cwb_reduction_rate_cites_schedule_6() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.sources == (CRA_FORM_TEXT,)
