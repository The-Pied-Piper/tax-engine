"""The NU479 line kinds (2025) are registered non-negative decimal amount kinds of `ca-nu`."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nu import nu479_support as s
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative


@pytest.mark.parametrize("identifier", s.ALL_LINES)
def test_the_line_kind_is_a_registered_non_negative_decimal_amount(identifier: str) -> None:
    kinds = nunavut_kinds()

    assert identifier in kinds.identifiers()
    kind = kinds.kind(identifier)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
