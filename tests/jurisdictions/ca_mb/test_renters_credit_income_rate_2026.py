"""The 2026 `ca-mb/renters_credit_income_rate` dataset, taken from the Manitoba Income Tax Act.

The Act prints the seniors top-up as "$357.14 and 0.8929%" for 2026; the amending Act changes it
only from January 1, 2027. Provisional until the 2026 form text is out.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/renters_credit_income_rate"
ACT = "https://web2.gov.mb.ca/laws/statutes/2026/pdf/c04426.pdf"


def test_2026_renters_credit_income_rate_value() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(D("0.008929"))
    assert data.tax_year == 2026


def test_2026_renters_credit_income_rate_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_renters_credit_income_rate_cites_the_act() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == (ACT,)


PROVISIONAL_HEADER = (
    "# Provisional: taken from the Manitoba Income Tax Act, subsection 5.6.1(4), in the text that "
    "S.M. 2026, c. 44, s. 5(3)(b) replaces from January 1, 2027, fetched 10 Dec 2026; to be "
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the Act prints the seniors top-up in the description of A in the formula of "
    'subsection 5.6.1(4) as "$357.14 and 0.8929%"; S.M. 2026, c. 44, ss. 5(3) and 62(6) replace '
    'it with "$385.71 and 0.9643%" only from January 1, 2027, so 0.8929% applies for 2026.'
)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (
        (root / "parameters" / "renters_credit_income_rate" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
