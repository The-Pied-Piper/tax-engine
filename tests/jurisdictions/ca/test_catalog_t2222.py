"""Registered kinds of Form T2222 "Northern Residents Deductions" (2025), in the
federal catalog (`tax_engine/jurisdictions/ca/catalog/t2222.py`).

The form `ca/t2222` runs once. Its starting figures are the days of line 1 and line 2 (counts),
the special work site benefits of line 4, line 14 and the box B total (amounts). The steps compute
lines 1, 2, 3, 5, 6, 7, 8, 10, 11, 12 (and the copy of net income it reads), 13, 15 (50% of the
box B total), 16 and 19. Lines 17 and 18 print another line unchanged, so each is read where it
is used and has no kind. The kinds are looked up by identifier, so a missing
kind fails the test that names it.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.artifact import ArtifactRegistry
from tests.jurisdictions.ca.catalog_snapshot import COUNTS, RECORD_LISTS, REGISTERED, SIGNED
from tests.kinds import non_negative

DAY_COUNTS = (
    "ca/t2222_line_1_days",
    "ca/t2222_line_1_days_checked",
    "ca/t2222_line_2_days",
    "ca/t2222_line_2_days_checked",
    "ca/t2222_line_6_days",
    "ca/t2222_line_6_days_checked",
    "ca/t2222_line_7_days",
    "ca/t2222_line_7_days_checked",
)
MONEY = (
    "ca/t2222_line_4",
    "ca/t2222_line_14",
    "ca/t2222_box_b_total",
    "ca/t2222_line_1",
    "ca/t2222_line_2",
    "ca/t2222_line_3",
    "ca/t2222_line_5",
    "ca/t2222_line_6",
    "ca/t2222_line_7",
    "ca/t2222_line_8",
    "ca/t2222_line_9",
    "ca/t2222_line_10",
    "ca/t2222_line_11",
    "ca/t2222_net_income_line_23600",
    "ca/t2222_line_12",
    "ca/t2222_line_13",
    "ca/t2222_line_15",
    "ca/t2222_line_16",
    "ca/t2222_line_19",
)
ALL = (*DAY_COUNTS, *MONEY)


@pytest.mark.parametrize("identifier", ALL)
def test_the_t2222_kind_is_registered_and_in_the_snapshot(
    registry: ArtifactRegistry, identifier: str
) -> None:
    assert registry.kind(identifier).identifier == identifier
    assert identifier in REGISTERED
    assert identifier not in RECORD_LISTS
    assert identifier not in SIGNED


@pytest.mark.parametrize("identifier", DAY_COUNTS)
def test_the_days_are_non_negative_counts(registry: ArtifactRegistry, identifier: str) -> None:
    kind = registry.kind(identifier)

    assert kind.value_type is int
    assert identifier in COUNTS
    assert non_negative(kind) is True


@pytest.mark.parametrize("identifier", MONEY)
def test_every_other_t2222_kind_is_a_non_negative_amount(
    registry: ArtifactRegistry, identifier: str
) -> None:
    kind = registry.kind(identifier)

    assert kind.value_type is Decimal
    assert identifier not in COUNTS
    assert non_negative(kind) is True
