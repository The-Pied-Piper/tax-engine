"""CountAtLeastFigure: a count that may not fall under an `amount` dataset's whole figure.

The mirror of `core/count_at_most_figure`, for a lower bound given as a figure. A count at or above
the figure is produced as is. A count below it is an
`InputBelowBoundError`, not raised up to the figure. A blank `count` is allowed: under a `pass_on` rule it
blanks the output and the minimum is not checked; without a rule it is refused. A figure that is not
a whole number is refused when wired. Records one `CountAtLeastFigureLine`.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import InputBelowBoundError, InvalidCapabilityError
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.trace import CountAtLeastFigureLine


@capability(identifier="count_at_least_figure")
class CountAtLeastFigure(Capability):
    """Produces `output`: the consumed `count`, unchanged, when it is at least the `minimum`."""

    PARAMETERS: ClassVar[Mapping[str, ParameterKind[Amount]]] = {"minimum": AMOUNT}
    CONSUMES: ClassVar[Mapping[str, type]] = {"count": int}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": int}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"count"})

    def __init__(
        self,
        minimum: ParameterDataset[Amount],
        count: ArtifactKind[int],
        output: ArtifactKind[int],
    ) -> None:
        """Wire the capability: its minimum dataset, the count checked, the count produced.

        Raises InvalidCapabilityError when the minimum is not a whole number.
        """
        super().__init__(count=count, output=output)
        figure = minimum.values.value
        if figure != figure.to_integral_value():
            raise InvalidCapabilityError(
                f"{type(self).__name__}: minimum {minimum.family} is {figure}, not a whole number"
            )
        self._minimum = minimum
        self._limit = int(figure)
        self._count = count
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        count = self._input(inputs, self._count).value
        if count < self._limit:
            raise InputBelowBoundError(
                f"{self._count.identifier} {count} is below {self._minimum.family} {self._limit}"
            )
        return CapabilityResult(
            outputs=(Artifact(self._output, count),),
            trace=(CountAtLeastFigureLine(self._output, self._count, count, self._minimum),),
        )
