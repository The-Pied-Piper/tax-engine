"""The `ca-qc/schedule_u_line_14_1_maximum_pensionable_earnings` datasets
(Schedule U, Part B, line 14.1).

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
FAMILY = "ca-qc/schedule_u_line_14_1_maximum_pensionable_earnings"
ROWS = {
    2025: {
        "0": "0.00",
        "1": "5941.67",
        "2": "11883.33",
        "3": "17825.00",
        "4": "23766.67",
        "5": "29708.33",
        "6": "35650.00",
        "7": "41591.67",
        "8": "47533.33",
        "9": "53475.00",
        "10": "59416.67",
        "11": "65358.33",
        "12": "71300.00",
    },
    2026: {
        "0": "0.00",
        "1": "6216.67",
        "2": "12433.33",
        "3": "18650.00",
        "4": "24866.67",
        "5": "31083.33",
        "6": "37300.00",
        "7": "43516.67",
        "8": "49733.33",
        "9": "55950.00",
        "10": "62166.67",
        "11": "68383.33",
        "12": "74600.00",
    },
}


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_rows_are_table_2_of_the_form(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT_BY_COUNT)

    assert data.values == AmountByCount(tuple((int(k), D(v)) for k, v in ROWS[year].items()))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
