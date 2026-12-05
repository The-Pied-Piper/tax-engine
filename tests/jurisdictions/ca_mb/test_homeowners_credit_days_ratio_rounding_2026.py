"""The 2026 `ca-mb/homeowners_credit_days_ratio_rounding` dataset: the rule of Form MB479 line 24,
the days at address divided by 365. The form prints no rounding for the quotient, which is inexact
(182 / 365), so it rounds half-up to twelve decimals, the project's choice, which is far finer
than a cent so that line 25 equals the exact product for every whole day count; line 25 then
rounds its product to the cent."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY, RoundingOnly
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/homeowners_credit_days_ratio_rounding"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-tc/5007-tc-25e.txt"


def test_2026_days_ratio_rounds_half_up_to_twelve_decimals() -> None:
    data = SOURCE.get(FAMILY, 2026, ROUNDING_ONLY)

    assert data.values == RoundingOnly()
    assert data.rounding == RoundTo(Decimal("0.000000000001"), RoundingMode.HALF_UP)


def test_2026_days_ratio_cites_the_form() -> None:
    assert SOURCE.get(FAMILY, 2026, ROUNDING_ONLY).sources == (CRA_FORM_TEXT,)


PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be confirmed "
    "against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: carried forward unchanged from the 2025 file; the 2026 form is not"
    " yet published."
)


def test_2026_days_ratio_is_for_tax_year_2026() -> None:
    assert SOURCE.get(FAMILY, 2026, ROUNDING_ONLY).tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (
        (root / "parameters" / "homeowners_credit_days_ratio_rounding" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
