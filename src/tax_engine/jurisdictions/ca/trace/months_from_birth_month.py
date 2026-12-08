"""Trace lines for the months of the tax year counted from the month of birth: Schedule 8 line A."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import ArtifactKind
from tax_engine.domain.blank import Blank
from tax_engine.domain.trace.base import TraceLine

__all__ = ["MonthsFromBirthMonthLine"]


@dataclass(frozen=True)
class MonthsFromBirthMonthLine(TraceLine):
    """The `result` produced as `output`: the months of the year counted from the month of birth
    `month_kind` (worth `month`, blank when left out) when `flag_kind` (worth `flag`) is 1, else 12.

    `includes_birth_month` says which months: those up to and including the month of birth when
    true, those after it when false.
    """

    output: ArtifactKind[int]
    flag_kind: ArtifactKind[int]
    flag: int
    month_kind: ArtifactKind[int]
    month: int | Blank
    includes_birth_month: bool
    result: int

    @property
    def amount(self) -> Decimal:
        """The months."""
        return Decimal(self.result)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
