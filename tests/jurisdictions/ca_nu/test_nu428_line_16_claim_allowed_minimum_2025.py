"""The 2025 fewest claims of the NU428 amount for an eligible dependant allowed beside the spouse
amount, checked against CRA's guide 5014-PC text (line 58160).

The count of whether the claim is allowed is 1 or 0; the minimum of 1 refuses a 0, so the two
amounts are never credited together.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tests.jurisdictions.ca_nu.nu428_support import parameter_source

D = Decimal
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5014-pc/5014-pc-25e.txt"


def test_2025_the_minimum_is_the_one_claim_allowed() -> None:
    data = parameter_source().get("ca-nu/nu428_line_16_claim_allowed_minimum", 2025, AMOUNT)

    assert data.values == Amount(D("1"))
    assert data.sources == (GUIDE,)
