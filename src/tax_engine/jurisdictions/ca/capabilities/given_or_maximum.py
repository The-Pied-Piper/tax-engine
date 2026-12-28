"""Given or maximum: a figure the filer gives, which may not exceed a maximum, else that maximum.

A given figure is the output, unchanged, when it is at most the `maximum`; above it is an
`InputAboveBoundError`, never capped. A blank `given` (rule `compute`) gives the `maximum` itself:
the filer who names no amount takes as much as the form allows. A blank figure with a maximum
below zero has no amount to take, so it is refused by the output kind, which is never negative.
"""

# Schedule 15 line 57.

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, Money
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.trace import AtMostLine
from tax_engine.jurisdictions.ca.trace import MaximumTakenLine


@capability(identifier="given_or_maximum")
class GivenOrMaximum(Capability):
    """Produces `output`: the `given` figure unchanged when it is at most the `maximum`, or, when
    `given` is blank, the `maximum`."""

    CONSUMES: ClassVar[Mapping[str, type]] = {"given": Decimal, "maximum": Decimal}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": Decimal}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"given"})

    def __init__(self, given: Money, maximum: Money, output: Money) -> None:
        """Wire the capability: the figure given, the maximum it may not exceed, the kind it
        produces."""
        super().__init__(given=given, maximum=maximum, output=output)
        self._given = given
        self._maximum = maximum
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        given = self._input(inputs, self._given)
        maximum = self._input(inputs, self._maximum).value
        if given.is_blank:
            return CapabilityResult(
                outputs=(Artifact(self._output, maximum),),
                trace=(
                    MaximumTakenLine(
                        output=self._output,
                        given=self._given,
                        maximum=self._maximum,
                        maximum_value=maximum,
                    ),
                ),
            )
        if given.value > maximum:
            raise InputAboveBoundError(
                f"{self._given.identifier} {given.value} is above "
                f"{self._maximum.identifier} {maximum}"
            )
        return CapabilityResult(
            # Adding 0 turns a given "-0" into 0, as the repo never produces a negative zero.
            outputs=(Artifact(self._output, given.value + Decimal(0)),),
            trace=(
                AtMostLine(
                    output=self._output,
                    amount_kind=self._given,
                    amount_value=given.value,
                    bound=self._maximum,
                    bound_value=maximum,
                ),
            ),
        )
