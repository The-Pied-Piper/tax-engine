"""CountAtMostFigureWithOthers: a count that, added to other counts, may not exceed a figure.

The shared-figure counterpart of `core/count_at_most_figure`, for counts that draw on one limit
between them (for example the days spent in each of two zones, together at most the days of the
year). The count is produced as is when it and the other counts add up to at most the `maximum`
dataset's whole figure. A total above the figure is an `InputAboveBoundError`, not capped. A blank
`count` is allowed: under a `pass_on` rule it blanks the output and the maximum is not checked;
without a rule it is refused. The other counts may not be blank. A figure that is not a whole number
is refused when wired. Records one `CountAtMostFigureWithOthersLine`.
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
from tax_engine.domain.trace import CountAtMostFigureWithOthersLine


@capability(identifier="count_at_most_figure_with_others")
class CountAtMostFigureWithOthers(Capability):
    """Produces `output`: the consumed `count`, unchanged, when it plus the `others` is at most the
    `maximum`."""

    PARAMETERS: ClassVar[Mapping[str, ParameterKind[Amount]]] = {"maximum": AMOUNT}
    CONSUMES: ClassVar[Mapping[str, type]] = {"count": int, "others": list[int]}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": int}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"count"})

    def __init__(
        self,
        maximum: ParameterDataset[Amount],
        count: ArtifactKind[int],
        others: tuple[ArtifactKind[int], ...],
        output: ArtifactKind[int],
    ) -> None:
        """Wire the capability: its maximum dataset, the count checked, the counts it shares the
        maximum with, in manifest order, and the count produced.

        Raises InvalidCapabilityError when the maximum is not a whole number or `others` is empty:
        a count with no other count is checked by `core/count_at_most_figure`.
        """
        super().__init__(count=count, others=others, output=output)
        if not others:
            raise InvalidCapabilityError(
                f"{type(self).__name__}: CONSUMES slot 'others' needs at least one kind, "
                "since a count with no other count is checked by core/count_at_most_figure"
            )
        figure = maximum.values.value
        if figure != figure.to_integral_value():
            raise InvalidCapabilityError(
                f"{type(self).__name__}: maximum {maximum.family} is {figure}, not a whole number"
            )
        self._maximum = maximum
        self._limit = int(figure)
        self._count = count
        self._others = others
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        count = self._input(inputs, self._count).value
        others = tuple((kind, self._input(inputs, kind).value) for kind in self._others)
        total = count + sum(value for _kind, value in others)
        if total > self._limit:
            parts = " plus ".join(
                f"{kind.identifier} {value}" for kind, value in ((self._count, count), *others)
            )
            raise InputAboveBoundError(
                f"{parts} total {total} is above {self._maximum.family} {self._limit}"
            )
        return CapabilityResult(
            outputs=(Artifact(self._output, count),),
            trace=(
                CountAtMostFigureWithOthersLine(
                    self._output, self._count, count, others, self._maximum
                ),
            ),
        )
