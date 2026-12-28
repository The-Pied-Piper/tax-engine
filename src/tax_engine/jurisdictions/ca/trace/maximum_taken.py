"""Trace line for a figure the filer left blank, taken as the maximum."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import Money
from tax_engine.domain.trace.base import TraceLine

__all__ = ["MaximumTakenLine"]


@dataclass(frozen=True)
class MaximumTakenLine(TraceLine):
    """The `given` kind was left blank, so `output` is the `maximum` (worth `maximum_value`)."""

    output: Money
    given: Money
    maximum: Money
    maximum_value: Decimal

    @property
    def amount(self) -> Decimal:
        """The maximum, as produced."""
        return self.maximum_value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
