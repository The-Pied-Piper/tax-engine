"""The 2025 `ca-qc/cwb_reduction_threshold_with_eligible_dependant` dataset.

It holds the printed $14,341.56 for a filer with an eligible dependant and no eligible spouse,
claimed whole.

CRA 5005-S6 (2025), page 4 or 5, "Line 24: ... If you had an eligible dependant but did not have
an eligible spouse, enter $14,341.56. ..."
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
# Quebec is not in `registrations.JURISDICTIONS` yet, so the source is built over its own packages.
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FAMILY = "ca-qc/cwb_reduction_threshold_with_eligible_dependant"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5005-s6/5005-s6-25e.txt"


def test_2025_cwb_reduction_threshold_with_eligible_dependant_is_14341_56() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.values == Credit(amount=D("14341.56"))


def test_2025_cwb_reduction_threshold_with_eligible_dependant_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_cwb_reduction_threshold_with_eligible_dependant_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)
