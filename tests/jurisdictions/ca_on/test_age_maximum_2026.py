"""The 2026 `ca-on/age_maximum` dataset, Worksheet ON428 (5006-d-25e.txt), Line 1 "Maximum amount
6,223.00" in 2025: the 2026 figure (6,342) is the indexed amount Ontario published in its 2026
Fall Statement (provisional), claimed whole (the `credit` kind). Rounds half-up to the cent, the
project's choice, as the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca-on/age_maximum"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-d/5006-d-25e.txt"
FALL_STATEMENT = "https://budget.ontario.ca/2026/fallstatement/provisions.html"
YEAR = 2026


def test_2026_age_maximum_is_6342_00() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.values == Credit(amount=D("6342.00"))


def test_2026_age_maximum_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_age_maximum_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.sources == (FALL_STATEMENT, CRA_FORM_TEXT)


def test_the_2026_file_is_provisional() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    lines = (root / "parameters" / "age_maximum" / "2026.yaml").read_text().splitlines()

    assert lines[0].startswith("# Provisional: taken from the Ontario 2026 Fall Statement page")


def test_2025_age_maximum_is_unchanged() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("6223.00"))
    assert data.sources == (CRA_FORM_TEXT,)
