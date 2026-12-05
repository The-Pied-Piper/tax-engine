"""The 2025 amount of `ca-mb/homeowners_credit_days_in_year`,
checked against Form MB479 (5007-TC, 2025).

Form MB479, line 24: "Number of days at address (total of column B above) Line 61163 divided by
365 =". The printed 365 is the days of the year, the divisor of
the days at the address. The figure is printed, so the dataset holds it as printed: the
`credit` kind, as `ca-mb/teaching_supplies_expenses_maximum` is.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/homeowners_credit_days_in_year"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-tc/5007-tc-25e.txt"


def test_2025_homeowners_credit_days_in_year_is_365() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("365"))


def test_2025_homeowners_credit_days_in_year_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_homeowners_credit_days_in_year_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
