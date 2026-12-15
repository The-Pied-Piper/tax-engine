"""The 2026 `ca-mb/family_tax_benefit_disabled_dependants_amount_line_8`
dataset, Schedule MB428-A line 8
(5007-a-25e.txt).

The printed $2,752 is claimed whole, so it is the `credit` kind. It rounds half-up to the cent,
the project's choice, as the form states no rounding rule.

Provisional: the 2026 form is not published, so the 2025 printed figure is carried forward.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/family_tax_benefit_disabled_dependants_amount_line_8"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-a/5007-a-25e.txt"


def test_2026_family_tax_benefit_disabled_dependants_amount_line_8_value_and_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("2752"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    text = (
        root / "parameters" / "family_tax_benefit_disabled_dependants_amount_line_8" / "2026.yaml"
    ).read_text()

    assert (
        "# Provisional: taken from the 2025 form text named in sources; to be confirmed against "
        "the 2026 form text when CRA publishes it.\n"
        "# Derivation: carried forward unchanged from the 2025 file; the 2026 form is not yet "
        "published.\n"
    ) in text
