"""The `ca-ns` spouse or common-law partner amount datasets (Form NS428, 5003-c-25e.txt), lines 11
to 13: the base 12,618.00, the income floor $874 and the maximum $11,744 for 2025, claimed whole
(the `credit` kind) and rounded half-up to the cent, as the form states no rounding rule. The 2026
files are provisional: the maximum is the 11,932 the province's indexation notice prints, the base
is that plus the floor, as the 2025 base is the 2025 maximum plus the floor, and the floor is
carried.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_packages,
    nova_scotia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(nova_scotia_packages().roots(), nova_scotia_parameter_parsers())
FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5003-c/5003-c-25e.txt"
NOTICE = (
    "https://notices.novascotia.ca/files/ftb-taxation/"
    "ftb-tn-personal-income-tax-indexation-update-2025-12-31.pdf"
)
FIGURES = [
    ("spouse_amount_base", 2025, "12618.00", (FORM_TEXT,)),
    ("spouse_amount_income_floor", 2025, "874", (FORM_TEXT,)),
    ("spouse_amount_maximum", 2025, "11744", (FORM_TEXT,)),
    ("spouse_amount_base", 2026, "12806.00", (NOTICE, FORM_TEXT)),
    ("spouse_amount_income_floor", 2026, "874", (FORM_TEXT,)),
    ("spouse_amount_maximum", 2026, "11932", (NOTICE,)),
]


@pytest.mark.parametrize(("family", "year", "amount", "sources"), FIGURES)
def test_the_figure_rounding_and_sources(
    family: str, year: int, amount: str, sources: tuple[str, ...]
) -> None:
    data = SOURCE.get(f"ca-ns/{family}", year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == sources
    assert data.tax_year == year


@pytest.mark.parametrize(("family", "year"), [(f, y) for f, y, _a, _s in FIGURES if y == 2026])
def test_each_2026_file_is_marked_provisional(family: str, year: int) -> None:
    root = nova_scotia_packages().roots()[Namespace("ca-ns")]
    first = (root / "parameters" / family / f"{year}.yaml").read_text().splitlines()[0]

    assert first.startswith("# Provisional:")
