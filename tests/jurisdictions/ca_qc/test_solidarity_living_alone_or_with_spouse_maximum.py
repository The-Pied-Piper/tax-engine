"""The `ca-qc` solidarity dataset of the most the line 12 and line 40 yes answers may add up to,
2025 and provisional 2026 (the 2026 file is carried forward from 2025).

Revenu Quebec TP-1.D.D-V (2025-12), Schedule D, lines 12 and 40. The form prints no such figure; the
maximum is the whole figure 1 that the refusal of both answers needs.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_qc as ca_qc_package
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_qc.support import (
    quebec_packages,
    quebec_parameter_parsers,
    quebec_units,
)

SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers(), quebec_units())
FAMILY = "ca-qc/solidarity_living_alone_or_with_spouse_maximum"
PARAMETERS = Path(ca_qc_package.__file__).parent / "parameters"
SOURCE_NAME = "Revenu Quebec TP-1.D.D-V (2025-12), Schedule D, lines 12 and 40"


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_maximum_is_the_whole_figure_1(year: int) -> None:
    data = SOURCE.get(FAMILY, year, AMOUNT)

    assert data.values == Amount(Decimal("1"))
    assert data.sources == (SOURCE_NAME,)
    assert data.rounding == NO_ROUNDING
    assert data.tax_year == year


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    head = (PARAMETERS / FAMILY.split("/")[1] / "2026.yaml").read_text().splitlines()

    assert head[0].startswith("# Provisional: taken from the 2025 form text named in sources")
    assert head[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
