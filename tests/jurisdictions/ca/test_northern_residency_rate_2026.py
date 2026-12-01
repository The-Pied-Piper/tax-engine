"""The 2026 `ca/northern_residency_rate` dataset, Form T2222 (2025 edition).

Form text: "Line 12: Enter your net income from line 23600 of your return multiplied by 20%".

Line 12 is a dollars-and-cents box, so the product rounds half-up to the cent on this dataset.
The 2026 form is not published: the figure is carried forward from 2025 as provisional.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca/northern_residency_rate"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/t2222/t2222-25e.txt"
YEAR = 2026
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be confirmed against the "
    "2026 form text when CRA publishes it."
)


def test_2026_residency_rate_is_20_percent() -> None:
    data = SOURCE.get(FAMILY, YEAR, RATE)

    assert data.values == Rate(D("0.20"))


def test_2026_residency_rate_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_residency_rate_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, YEAR, RATE)

    assert data.sources == (CRA_FORM_TEXT,)


def test_2026_residency_rate_file_is_provisional() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    text = (root / "parameters" / "northern_residency_rate" / "2026.yaml").read_text()

    assert text.splitlines()[0] == PROVISIONAL_HEADER
