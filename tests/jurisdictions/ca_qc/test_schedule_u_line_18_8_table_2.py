"""The `ca-qc/schedule_u_line_18_8_additional_maximum_pensionable_earnings` datasets
(Schedule U, Part B, line 18.8).

Revenu Quebec TP-1.D-V (2025-12), Schedule U, Table 2 "Monthly proportions". The 2025 rows are the
table as printed in its column, plus the added 0-month row. The 2026 rows are the provisional ones,
the 2026 annual figure times the months over 12 rounded half-up to the cent.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.jurisdictions.ca.parameter_shapes.amount_by_count import (
    AMOUNT_BY_COUNT,
    AmountByCount,
)
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
DATASETS = (
    Path(__file__).parents[3] / "src" / "tax_engine" / "jurisdictions" / "ca_qc" / "parameters"
)
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FAMILY = "ca-qc/schedule_u_line_18_8_additional_maximum_pensionable_earnings"
ROWS = {
    2025: {
        "0": "0.00",
        "1": "6766.67",
        "2": "13533.33",
        "3": "20300.00",
        "4": "27066.67",
        "5": "33833.33",
        "6": "40600.00",
        "7": "47366.67",
        "8": "54133.33",
        "9": "60900.00",
        "10": "67666.67",
        "11": "74433.33",
        "12": "81200.00",
    },
    2026: {
        "0": "0.00",
        "1": "7083.33",
        "2": "14166.67",
        "3": "21250.00",
        "4": "28333.33",
        "5": "35416.67",
        "6": "42500.00",
        "7": "49583.33",
        "8": "56666.67",
        "9": "63750.00",
        "10": "70833.33",
        "11": "77916.67",
        "12": "85000.00",
    },
}


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_rows_are_table_2_of_the_form(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT_BY_COUNT)

    assert data.values == AmountByCount(tuple((int(k), D(v)) for k, v in ROWS[year].items()))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_the_2025_rows_cite_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, AMOUNT_BY_COUNT)

    assert data.sources == (
        "Revenu Quebec TP-1.D-V (2025-12), Schedule U (TP-1.D.U-V), Part B and Table 2",
    )


def test_the_2026_rows_are_provisional_and_state_their_derivation() -> None:
    path = DATASETS / FAMILY.split("/")[1] / "2026.yaml"
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional: taken from T4127 (Jan 2026)")
    assert lines[1].startswith("# Derivation: calculated: annual figure x n/12")


@pytest.mark.parametrize("year", [2025, 2026])
def test_each_row_is_the_annual_figure_times_months_over_12(year: int) -> None:
    rows = ROWS[year]
    annual = D(rows["12"])

    assert all(
        D(rows[str(n)]) == (annual * n / 12).quantize(D("0.01"), ROUND_HALF_UP) for n in range(13)
    )
