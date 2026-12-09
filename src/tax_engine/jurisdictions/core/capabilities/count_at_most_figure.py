"""CountAtMostFigure: a count that may not exceed an `amount` dataset's whole figure.

The figure-from-data counterpart of `core/count_at_most`, for a maximum the form prints rather than
another artifact. A count at or below the figure is produced as is. A count above it is an
`InputAboveBoundError`, not capped. A blank `count` is allowed: under a `pass_on` rule it blanks the
output and the maximum is not checked; without a rule it is refused. A figure that is not a whole
number is refused when wired. Records one `CountAtMostFigureLine`.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import InputAboveBoundError, InvalidCapabilityError
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.trace import CountAtMostFigureLine


@capability(identifier="count_at_most_figure")
class CountAtMostFigure(Capability):
    """Produces `output`: the consumed `count`, unchanged, when it is at most the `maximum`."""

    PARAMETERS: ClassVar[Mapping[str, ParameterKind[Amount]]] = {"maximum": AMOUNT}
    CONSUMES: ClassVar[Mapping[str, type]] = {"count": int}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": int}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"count"})

    def __init__(
        self,
        maximum: ParameterDataset[Amount],
        count: ArtifactKind[int],
        output: ArtifactKind[int],
    ) -> None:
        """Wire the capability: its maximum dataset, the count checked, the count produced.

        Raises InvalidCapabilityError when the maximum is not a whole number.
        """
        super().__init__(count=count, output=output)
        figure = maximum.values.value
        if figure != figure.to_integral_value():
            raise InvalidCapabilityError(
                f"{type(self).__name__}: maximum {maximum.family} is {figure}, not a whole number"
            )
        self._maximum = maximum
        self._limit = int(figure)
        self._count = count
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        count = self._input(inputs, self._count).value
        if count > self._limit:
            raise InputAboveBoundError(
                f"{self._count.identifier} {count} is above {self._maximum.family} {self._limit}"
            )
        return CapabilityResult(
            outputs=(Artifact(self._output, count),),
            trace=(CountAtMostFigureLine(self._output, self._count, count, self._maximum),),
        )
