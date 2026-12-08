"""The 2025 `ca-qc/work_premium_rate_designated_child` dataset.

It holds the printed 30% for a filer who designated a child on line 50, held as a rate of 0.3.

Revenu Quebec TP-1.D-V (2025-12), Schedule P (TP-1.D.P-V), Part E, section 2, line 74: "If you
designated a child on line 50, enter 30%. Otherwise, enter 11.6%."
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
# Quebec is not in `registrations.JURISDICTIONS` yet, so the source is built over its own packages.
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FAMILY = "ca-qc/work_premium_rate_designated_child"
SOURCE_FORM = "Revenu Quebec TP-1.D-V (2025-12), Schedule P (TP-1.D.P-V), Part E"


def test_2025_work_premium_rate_designated_child_is_0_3() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.values == Rate(D("0.3"))


def test_2025_work_premium_rate_designated_child_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_work_premium_rate_designated_child_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, RATE)

    assert data.sources == (SOURCE_FORM,)
