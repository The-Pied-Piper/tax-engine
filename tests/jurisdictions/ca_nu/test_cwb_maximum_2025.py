"""The 2025 figure of `ca-nu/cwb_maximum`, checked against Schedule 6 (5014-S6, 2025, Nunavut
edition).

CRA 5014-S6 (2025), "Line 21: If you had an eligible spouse or an eligible dependant, enter
$2,435. If not, enter $1,621." The filer takes the branch for no eligible spouse and no eligible
dependant where the line prints one, so the dataset holds 1621.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nu.support import nunavut_packages, nunavut_parameter_parsers

D = Decimal
# Nunavut is not in `registrations.JURISDICTIONS` yet, so the source is built over its own packages.
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
FAMILY = "ca-nu/cwb_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-s6/5014-s6-25e.txt"


def test_2025_cwb_maximum_is_1621() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("1621"))


def test_2025_cwb_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_cwb_maximum_cites_schedule_6() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
