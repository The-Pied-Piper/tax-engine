"""The `ca-qc/schedule_k_month_months` dataset, 2025 and provisional 2026.

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1: each month checked counts as one
month. The form prints no table; the dataset turns a month's checked count into a figure of months,
so 0 gives 0 and 1 gives 1. The 2026 file is carried forward from 2025 and marked provisional.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package

FAMILY = "ca-qc/schedule_k_month_months"
DIRECTORY = Path(ca_qc_package.__file__).parent / "parameters" / "schedule_k_month_months"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when Revenu Quebec publishes it."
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


def test_the_2026_file_is_marked_provisional() -> None:
    assert (DIRECTORY / "2026.yaml").read_text().splitlines()[0] == PROVISIONAL_HEADER
