"""The `ca-qc/schedule_u_line_13_personal_qpp_exemption` datasets
(Schedule U, Part B, line 13).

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
FAMILY = "ca-qc/schedule_u_line_13_personal_qpp_exemption"
ROWS = {
    2025: {
        "0": "0.00",
        "1": "291.67",
        "2": "583.33",
        "3": "875.00",
        "4": "1166.67",
        "5": "1458.33",
        "6": "1750.00",
        "7": "2041.67",
        "8": "2333.33",
        "9": "2625.00",
        "10": "2916.67",
        "11": "3208.33",
        "12": "3500.00",
    },
    2026: {
        "0": "0.00",
        "1": "291.67",
        "2": "583.33",
        "3": "875.00",
        "4": "1166.67",
        "5": "1458.33",
        "6": "1750.00",
        "7": "2041.67",
        "8": "2333.33",
        "9": "2625.00",
        "10": "2916.67",
        "11": "3208.33",
        "12": "3500.00",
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
