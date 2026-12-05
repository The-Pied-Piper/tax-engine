"""CountAtMost: a count that may not exceed another count, passed on unchanged.

A count at or below the maximum is produced as is. A count above the maximum is an
`InputAboveBoundError`, not capped. A blank `count` is allowed: under a `pass_on` rule it blanks the
output and the maximum is not checked; without a rule it is refused. Records one `CountAtMostLine`.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.trace import CountAtMostLine


@capability(identifier="count_at_most")
class CountAtMost(Capability):
    """Produces `output`: the consumed `count`, unchanged, when it is at most the `maximum`."""

    CONSUMES: ClassVar[Mapping[str, type]] = {"count": int, "maximum": int}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": int}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"count"})

    def __init__(
        self, count: ArtifactKind[int], maximum: ArtifactKind[int], output: ArtifactKind[int]
    ) -> None:
        """Wire the capability: the count checked, the count it may not exceed, the one produced."""
        super().__init__(count=count, maximum=maximum, output=output)
        self._count = count
        self._maximum = maximum
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        count = self._input(inputs, self._count).value
        maximum = self._input(inputs, self._maximum).value
        if count > maximum:
            raise InputAboveBoundError(
                f"{self._count.identifier} {count} is above {self._maximum.identifier} {maximum}"
            )
        return CapabilityResult(
            outputs=(Artifact(self._output, count),),
            trace=(
                CountAtMostLine(
                    output=self._output,
                    count_kind=self._count,
                    count=count,
                    maximum_kind=self._maximum,
                    maximum=maximum,
                ),
            ),
        )
