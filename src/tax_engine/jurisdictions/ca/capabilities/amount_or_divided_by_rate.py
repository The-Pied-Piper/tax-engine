"""AmountOrDividedByRate: an amount, or another figure divided by a rate, chosen by a threshold.

At or below the `limit` threshold the output is `amount`, over it `dividend` divided exactly by the
rate (5.05% divides as 2,000/101). Rounded once; under `rounding: none` an inexact division raises
`decimal.Inexact`.

Either figure may be blank under `compute`. Both blank is a return with no figure to enter, read as
0 and 0. A blank `dividend` over the threshold is refused, naming it. A blank `amount` with a
`dividend` given is refused too, naming it, as it is not known which branch applies.
"""

# Schedule 11 line 11: "Enter the amount from line 26000 of your return on line 11 if it is $57,375
# or less. If it is more than $57,375, enter the result of the following calculation: Amount from
# line 76 of your return divided by 14.5%".

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from fractions import Fraction as ExactFraction
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, Money
from tax_engine.domain.blank import BLANK, Blank
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tax_engine.domain.trace import AmountOrDividedByRateLine


@capability(identifier="amount_or_divided_by_rate")
class AmountOrDividedByRate(Capability):
    """Produces `output`: the consumed `amount` when it is at or below the `limit` dataset's
    threshold, otherwise the consumed `dividend` divided by the dataset's rate."""

    PARAMETERS: ClassVar[Mapping[str, ParameterKind[ThresholdRate]]] = {"limit": THRESHOLD_RATE}
    CONSUMES: ClassVar[Mapping[str, type]] = {"amount": Decimal, "dividend": Decimal}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": Decimal}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"amount", "dividend"})

    def __init__(
        self,
        limit: ParameterDataset[ThresholdRate],
        amount: Money,
        dividend: Money,
        output: Money,
    ) -> None:
        """Wire the capability: its dataset, the kind tested, the kind divided, the kind
        produced."""
        super().__init__(amount=amount, dividend=dividend, output=output)
        self._limit = limit
        self._amount = amount
        self._dividend = dividend
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        amount = self._figure(inputs, self._amount)
        dividend = self._figure(inputs, self._dividend)
        limit, rounding = self._limit.values, self._limit.rounding
        if amount is BLANK and dividend is BLANK:
            amount = dividend = Decimal(0)
        amount, dividend = self._given(amount, dividend, limit.threshold)
        # Inclusive: an amount equal to the threshold passes through.
        chosen = (
            amount
            if amount <= limit.threshold
            else ExactFraction(dividend) / ExactFraction(limit.rate.value)
        )
        result = rounding.apply(chosen)
        return CapabilityResult(
            outputs=(Artifact(self._output, result),),
            trace=(
                AmountOrDividedByRateLine(
                    self._output,
                    self._amount,
                    amount,
                    self._dividend,
                    dividend,
                    limit,
                    rounding,
                    result,
                ),
            ),
        )

    def _figure(self, inputs: tuple[Artifact[Any], ...], kind: Money) -> Decimal | Blank:
        """The figure of `kind`, or BLANK when the filer left it blank."""
        artifact = self._input(inputs, kind)
        return BLANK if artifact.is_blank else artifact.value

    def _given(
        self, amount: Decimal | Blank, dividend: Decimal | Blank, threshold: Decimal
    ) -> tuple[Decimal, Decimal]:
        """The two figures as numbers, refusing a blank the form needs: the amount when a dividend
        is given, or the dividend when the amount is over the threshold."""
        if amount is BLANK:
            raise BlankNotAllowedError(
                f"AmountOrDividedByRate: {self._amount.label!r} was left blank, so it cannot be "
                f"told whether {self._output.label!r} is it or {self._dividend.label!r} divided"
            )
        if dividend is BLANK:
            if amount > threshold:
                raise BlankNotAllowedError(
                    f"AmountOrDividedByRate: {self._dividend.label!r} was left blank, so "
                    f"{self._output.label!r} cannot be worked out over {threshold}"
                )
            dividend = Decimal(0)
        return amount, dividend
