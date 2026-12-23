"""Trace line for whether a chart child is the dependant of Schedule 5 line 30400: NS428 and NU428
line 18."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import ArtifactKind
from tax_engine.domain.blank import Blank
from tax_engine.domain.trace.base import TraceLine

__all__ = ["ChildNotEligibleDependantLine"]


@dataclass(frozen=True)
class ChildNotEligibleDependantLine(TraceLine):
    """The `counted` figure produced as `output`: 0 when the child's `year` of birth is the
    `dependant_year` of birth of the dependant on Schedule 5, else 1; a blank `dependant_year` (no
    dependant named) gives 1.
    """

    output: ArtifactKind[int]
    year_kind: ArtifactKind[int]
    year: int
    dependant_year_kind: ArtifactKind[int]
    dependant_year: int | Blank
    counted: int

    @property
    def amount(self) -> Decimal:
        """The 1 or 0."""
        return Decimal(self.counted)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
