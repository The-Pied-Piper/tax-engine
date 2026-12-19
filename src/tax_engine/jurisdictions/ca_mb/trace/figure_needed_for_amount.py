"""Trace line for a figure that an amount above 0 needs: passed on once the need is met."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import Money
from tax_engine.domain.trace.base import TraceLine

__all__ = ["FigureNeededForAmountLine"]


@dataclass(frozen=True)
class FigureNeededForAmountLine(TraceLine):
    """`output` = `figure_kind` (worth `figure_value`), unchanged, with `amount_kind` (worth
    `amount_value`) the amount that needed it.

    `given` is False only when `amount_value` is 0, which needs no figure, so the figure reads 0. A
    blank figure with an amount above 0 is an error and records no line.
    """

    output: Money
    figure_kind: Money
    figure_value: Decimal
    amount_kind: Money
    amount_value: Decimal
    given: bool

    @property
    def amount(self) -> Decimal:
        """The figure, as produced."""
        return self.figure_value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
