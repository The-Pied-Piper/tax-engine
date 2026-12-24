"""The `ca-qc/schedule_k_month_months` dataset, 2025 and provisional 2026.

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1: each month checked counts as one
month. The form prints no table; the dataset turns a month's checked count into a figure of months,
so 0 gives 0 and 1 gives 1. The 2026 file is carried forward from 2025 and marked provisional.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import NoAmountForCountError
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.jurisdictions.ca.capabilities.amount_by_count import AmountForCount
from tax_engine.jurisdictions.ca.parameter_shapes.amount_by_count import (
    AMOUNT_BY_COUNT,
    AmountByCount,
)
from tests.jurisdictions.ca_qc.support import (
    quebec_packages,
    quebec_parameter_parsers,
    quebec_units,
)

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers(), quebec_units())
# Made up for this test and not registered: the month's checked count, and the figure read.
CHECKED = CountKind("ex/checked")
FIGURE = AmountKind("ex/figure")

FAMILY = "ca-qc/schedule_k_month_months"
DIRECTORY = Path(ca_qc_package.__file__).parent / "parameters" / "schedule_k_month_months"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when Revenu Quebec publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    + "the 2026 form is not yet published."
)


def _expected(year: int) -> dict[str, Any]:
    return {
        "family": FAMILY,
        "tax_year": year,
        "kind": "amount_by_count",
        "sources": ["Revenu Quebec TP-1.D.K-V (2025-12)"],
        "rounding": {"increment": "0.01", "mode": "half_up"},
        "amounts": {"0": "0", "1": "1"},
    }


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_file_holds_the_pinned_figures(year: int) -> None:
    assert yaml.safe_load((DIRECTORY / f"{year}.yaml").read_text()) == _expected(year)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = (DIRECTORY / "2026.yaml").read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_loaded_table_reads_each_checked_count_and_rounds_to_the_cent(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT_BY_COUNT)

    assert data.values == AmountByCount(((0, D("0")), (1, D("1"))))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize(("checked", "months"), [(0, "0.00"), (1, "1.00")])
def test_reads_the_row_for_the_checked_count(checked: int, months: str) -> None:
    capability = AmountForCount(SOURCE.get(FAMILY, 2025, AMOUNT_BY_COUNT), CHECKED, FIGURE)

    assert capability.compute((Artifact(CHECKED, checked),)).outputs[0].value == D(months)


def test_a_checked_count_with_no_row_is_refused() -> None:
    capability = AmountForCount(SOURCE.get(FAMILY, 2025, AMOUNT_BY_COUNT), CHECKED, FIGURE)

    with pytest.raises(NoAmountForCountError):
        capability.compute((Artifact(CHECKED, 2),))
