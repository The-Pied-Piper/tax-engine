"""The 2026 `ca-nu/nu428_line_16_claim_allowed_minimum` dataset: the 2025 figure, carried forward.

Provisional until the 2026 form is published; the dataset header says so."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tests.jurisdictions.ca_nu.nu428_support import parameter_source

FAMILY = "ca-nu/nu428_line_16_claim_allowed_minimum"


def test_2026_minimum_is_1() -> None:
    assert parameter_source().get(FAMILY, 2026, AMOUNT).values == Amount(Decimal(1))
