"""The `ca-qc/schedule_u_line_13_personal_qpp_exemption` datasets
(Schedule U, Part B, line 13).

Revenu Quebec TP-1.D-V (2025-12), Schedule U, Table 2 "Monthly proportions". The 2025 rows are the
table as printed in its column, plus the added 0-month row. The 2026 rows are the provisional ones,
the 2026 annual figure times the months over 12 rounded half-up to the cent.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.jurisdictions.ca.parameter_shapes.amount_by_count import (
    AMOUNT_BY_COUNT,
    AmountByCount,
)
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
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
