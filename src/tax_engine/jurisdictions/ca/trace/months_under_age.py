"""Trace line for the months of the tax year a child is under an age: NS428 and PE428 line 18."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import ArtifactKind
from tax_engine.domain.trace.base import TraceLine

__all__ = ["MonthsUnderAgeLine"]


@dataclass(frozen=True)
class MonthsUnderAgeLine(TraceLine):
    """The `months` produced as `output`: the months of `tax_year` whose first day is on or after
    the date of birth (`year`, `month` and `day`, read from their kinds) and before the child
    reaches `age`.
    """

    output: ArtifactKind[Decimal]
    year_kind: ArtifactKind[int]
    year: int
    month_kind: ArtifactKind[int]
    month: int
    day_kind: ArtifactKind[int]
    day: int
    age: int
    tax_year: int
    months: Decimal

    @property
    def amount(self) -> Decimal:
        """The months."""
        return self.months

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
