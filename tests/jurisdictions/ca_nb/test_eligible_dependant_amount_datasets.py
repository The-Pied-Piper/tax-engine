"""The `ca-nb/eligible_dependant_amount_base` and `ca-nb/eligible_dependant_amount_maximum`
datasets, Form NB428 (CRA 5004-C, 5004-c-25e.txt): line 14 "Base amount 11,550.00" and line 16
"(maximum $10,499)", claimed whole (the `credit` kind), rounded half-up to the cent. The 2026
figures are provisional: the 2025 figures indexed by New Brunswick's 2026 factor 1.02, to the
nearest dollar, halves up (11,781.00 and 10,709.00), as for the 2026 age amount.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nb.support import (
    new_brunswick_packages,
    new_brunswick_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(new_brunswick_packages().roots(), new_brunswick_parameter_parsers())
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5004-c/5004-c-25e.txt"


@pytest.mark.parametrize(
    ("family", "year", "amount"),
    [
        ("ca-nb/eligible_dependant_amount_base", 2025, "11550.00"),
        ("ca-nb/eligible_dependant_amount_maximum", 2025, "10499"),
        ("ca-nb/eligible_dependant_amount_base", 2026, "11781.00"),
        ("ca-nb/eligible_dependant_amount_maximum", 2026, "10709"),
    ],
)
def test_the_printed_figure_is_claimed_whole_and_rounds_half_up_to_the_cent(
    family: str, year: int, amount: str
) -> None:
    data = SOURCE.get(family, year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
