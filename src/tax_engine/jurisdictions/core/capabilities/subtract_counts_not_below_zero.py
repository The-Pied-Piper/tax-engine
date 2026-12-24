"""SubtractCountsNotBelowZero: takes one count artifact off another, floored at zero.

The counts version of `core/subtract_not_below_zero`, which does the same with money amounts. The
difference of whole numbers is exact, so nothing is rounded. A blank count takes a fallback or
`pass_on`, one rule for each slot.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.trace import SubtractedCountsNotBelowZeroLine


@capability(identifier="subtract_counts_not_below_zero")
class SubtractCountsNotBelowZero(Capability):
    """Produces `output`: the consumed `count` less the consumed `less`, never below zero."""

    CONSUMES: ClassVar[Mapping[str, type]] = {"count": int, "less": int}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": int}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"count", "less"})

    def __init__(
        self,
        count: ArtifactKind[int],
        less: ArtifactKind[int],
        output: ArtifactKind[int],
    ) -> None:
        """Wire the capability: the kind it starts from, the kind taken off, the kind produced."""
        super().__init__(count=count, less=less, output=output)
        self._count = count
        self._less = less
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        count = self._input(inputs, self._count).value
        less = self._input(inputs, self._less).value
        result = max(count - less, 0)
        return CapabilityResult(
            outputs=(Artifact(self._output, result),),
            trace=(
                SubtractedCountsNotBelowZeroLine(
                    output=self._output,
                    minuend=self._count,
                    minuend_count=count,
                    subtrahend=self._less,
                    subtrahend_count=less,
                    result=result,
                ),
            ),
        )
