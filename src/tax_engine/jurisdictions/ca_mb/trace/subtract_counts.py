"""Trace line for a count that has others taken off it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import ArtifactKind
from tax_engine.domain.trace.base import TraceLine

__all__ = ["SubtractedCountsLine"]


@dataclass(frozen=True)
class SubtractedCountsLine(TraceLine):
    """`output` = `minuend` less `subtrahend` (each a count kind with its count): `result` is the
    difference.

    Whole numbers are exact, so nothing is rounded.
    """

    output: ArtifactKind[int]
    minuend: ArtifactKind[int]
    minuend_count: int
    subtrahend: ArtifactKind[int]
    subtrahend_count: int
    result: int

    @property
    def amount(self) -> Decimal:
        """The difference."""
        return Decimal(self.result)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
