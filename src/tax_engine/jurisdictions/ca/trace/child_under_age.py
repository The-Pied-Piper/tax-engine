"""Trace line for whether a child is under an age at any time in the tax year: NU428 line 18."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import ArtifactKind
from tax_engine.domain.trace.base import TraceLine

__all__ = ["ChildUnderAgeLine"]


@dataclass(frozen=True)
class ChildUnderAgeLine(TraceLine):
    """The `counted` figure produced as `output`: 1 when the child of the date of birth (`year`,
    `month` and `day`, read from their kinds) is under `age` at any time in `tax_year`, else 0.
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
    counted: Decimal

    @property
    def amount(self) -> Decimal:
        """The 1 or 0."""
        return self.counted

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
