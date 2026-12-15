"""Figure needed for an amount: a money figure passed on unchanged, refused when it was left blank
while an amount above 0 is claimed.

Schedule MB(S2) lines 6 to 8 are the figures from their Form MB428 that line 9 adds and line 10
takes off their income. A figure left out reads as 0 there, which raises line 10 and lowers the
transfer of line 4, so the transfer of an amount above 0 is claimed on a figure that was never
given. A blank `figure` with an `amount` above 0 is refused, naming it; an explicit 0 is accepted.
An `amount` of 0 claims nothing, so a blank `figure` reads as 0. A blank `amount` is refused.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, Money
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.jurisdictions.ca_mb.trace import FigureNeededForAmountLine


@capability(identifier="figure_needed_for_amount")
class FigureNeededForAmount(Capability):
    """Produces `output`: the consumed `figure`, unchanged, refused when it is blank and `amount`
    is above 0; 0 when it is blank and `amount` is 0."""

    CONSUMES: ClassVar[Mapping[str, type]] = {"amount": Decimal, "figure": Decimal}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": Decimal}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"figure"})

    def __init__(self, amount: Money, figure: Money, output: Money) -> None:
        """Wire the capability: the amount claimed, the figure it needs, the kind produced."""
        super().__init__(amount=amount, figure=figure, output=output)
        self._amount = amount
        self._figure = figure
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        amount = self._input(inputs, self._amount).value
        figure = self._input(inputs, self._figure)
        if figure.is_blank and amount > 0:
            raise BlankNotAllowedError(
                f"{type(self).__name__}: {self._figure.label!r} was left blank, so "
                f"{self._amount.label!r} of {amount} cannot be claimed; give it, or 0 if their "
                "Form MB428 has nothing on that line"
            )
        value = Decimal(0) if figure.is_blank else figure.value
        return CapabilityResult(
            outputs=(Artifact(self._output, value),),
            trace=(
                FigureNeededForAmountLine(
                    output=self._output,
                    figure_kind=self._figure,
                    figure_value=value,
                    amount_kind=self._amount,
                    amount_value=amount,
                    given=not figure.is_blank,
                ),
            ),
        )
