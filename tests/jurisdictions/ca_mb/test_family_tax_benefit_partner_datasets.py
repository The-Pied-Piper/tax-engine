"""The Schedule MB428-A line 5 and 6 credit datasets (2025 and provisional 2026), checked against
Schedule MB428-A (5007-A, 2025).

Line 5: "Age amount for spouse or common-law partner who was born in 1960 or earlier Claim $2,065".
Line 6: "Disability amount for spouse or common-law partner Claim $2,752". The figures are held as
printed; 2026 carries them forward until the 2026 form is published. Both round half-up to the
cent, the project's choice. The conditions datasets have their own test module.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
PARAMETERS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "parameters"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-a/5007-a-25e.txt",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt",
)
PROVISIONAL = (
    "# Provisional: taken from the 2025 form text named in sources; to be confirmed against "
    "the 2026 form text when CRA publishes it."
)
DERIVATION = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    "the 2026 form is not yet published."
)
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


FAMILIES = (
    "ca-mb/family_tax_benefit_partner_age_amount_line_5",
    "ca-mb/family_tax_benefit_partner_disability_amount_line_6",
)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("family", "amount"),
    [
        ("ca-mb/family_tax_benefit_partner_age_amount_line_5", "2065"),
        ("ca-mb/family_tax_benefit_partner_disability_amount_line_6", "2752"),
    ],
)
def test_the_printed_claim_is_held_whole(year: int, family: str, amount: str) -> None:
    data = SOURCE.get(family, year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == CENT
    assert data.sources == SOURCES
    assert data.tax_year == year


def _provisional_header(family: str) -> list[str]:
    path = PARAMETERS / family.removeprefix("ca-mb/") / "2026.yaml"
    return path.read_text(encoding="utf-8").splitlines()[:2]


@pytest.mark.parametrize("family", FAMILIES)
def test_the_2026_file_is_provisional_and_states_its_derivation(family: str) -> None:
    assert _provisional_header(family) == [PROVISIONAL, DERIVATION]
