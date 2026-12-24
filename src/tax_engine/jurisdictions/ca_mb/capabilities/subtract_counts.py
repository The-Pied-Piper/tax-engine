"""Subtract counts: the dependants the guide bars taken off the number of dependants claimed.

MB479 lines 14 to 16 count claims, disabled dependants and dependent children; guide 5007-PC bars
the personal tax credit for a dependant who received social assistance payments or was confined to
a prison, so those are taken off the number before it is multiplied. The difference of whole numbers
is exact, so nothing is rounded. A `less` above the `count` is an `InputAboveBoundError`, not a
floor at zero. A blank count takes a fallback or `pass_on`, one rule for each slot.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.jurisdictions.ca_mb.trace import SubtractedCountsLine


@capability(identifier="subtract_counts")
class SubtractCounts(Capability):
    """Produces `output`: the consumed `count` less the consumed `less`, which may not exceed it."""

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
        if less > count:
            raise InputAboveBoundError(
                f"{self._less.identifier} {less} is above {self._count.identifier} {count}"
            )
        result = count - less
        return CapabilityResult(
            outputs=(Artifact(self._output, result),),
            trace=(
                SubtractedCountsLine(
                    output=self._output,
                    minuend=self._count,
                    minuend_count=count,
                    subtrahend=self._less,
                    subtrahend_count=less,
                    result=result,
                ),
            ),
        )
