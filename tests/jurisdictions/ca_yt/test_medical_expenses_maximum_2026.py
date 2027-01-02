"""The 2026 `ca-yt/medical_expenses_maximum` dataset, provisional.

Pins the 2026 figure, rounding, sources, tax year and the two header comment lines of the file,
and that it equals the federal ceiling.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
    yukon_units,
)

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers(), yukon_units())
FAMILY = "ca-yt/medical_expenses_maximum"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt",
    "https://www.canada.ca/en/revenue-agency/services/tax/individuals/"
    "frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html",
    "https://laws.yukon.ca/cms/images/LEGISLATION/PRINCIPAL/2002/2002-0118/2002-0118.pdf",
)
PROVISIONAL_HEADER = (
    '# Provisional: taken from the CRA page "Indexation adjustment for personal income tax and '
    'benefit amounts" (2026); to be confirmed against the 2026 form text when CRA publishes it.'
)
DERIVATION_HEADER = (
    '# Derivation: 2890 as published for 2026 on the CRA page, row "Medical expense tax credit '
    '(3% of net income ceiling)" (page dated 2026-11-26, fetched 9 Dec 2026); Yukon follows the '
    "federal ceiling, as its Income Tax Act s.6(29)(b) and (30) work from the federal s.118.2 "
    "deduction; the 2026 form is not yet published, so it is unconfirmed."
)


def test_2026_medical_expenses_maximum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("2890"))
    assert data.unit == yukon_units().unit("ca/cad")


def test_2026_medical_expenses_maximum_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_medical_expenses_maximum_sources() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.sources == SOURCES


def test_2026_medical_expenses_maximum_is_for_tax_year_2026() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = yukon_packages().roots()[Namespace("ca-yt")]
    path = root / "parameters" / "medical_expenses_maximum" / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_2026_maximum_is_the_published_federal_ceiling() -> None:
    federal = SOURCE.get("ca/medical_threshold_ceiling", 2026, AMOUNT)
    assert SOURCE.get(FAMILY, 2026, AMOUNT).values == federal.values
