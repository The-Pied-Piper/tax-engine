"""Trace line for an amount that needs one of two figures: passed on once the need is met."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import Money
from tax_engine.domain.trace.base import TraceLine

__all__ = ["AmountNeedingAFigureLine"]


@dataclass(frozen=True)
class AmountNeedingAFigureLine(TraceLine):
    """`output` = `amount_kind` (worth `amount_value`), unchanged, with `given` the figures of the
    capability's two that were not blank, in slot order.

    `given` is empty only when `amount_value` is 0, which needs no figure. An amount above 0 with
    neither figure given is an error and records no line.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    given: tuple[Money, ...]

    @property
    def amount(self) -> Decimal:
        """The amount, as produced."""
        return self.amount_value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
