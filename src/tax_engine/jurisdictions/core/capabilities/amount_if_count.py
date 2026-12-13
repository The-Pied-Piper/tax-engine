"""AmountIfCount: a money artifact when a count artifact is not 0, else a blank.

The output is the consumed `amount`, unchanged, for a count of 1 or more, and blank for a count of 0
(a blank is no claim, which is not the same as an amount of 0). Nothing is rounded.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind, Money
from tax_engine.domain.blank import BLANK
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.trace import AmountIfCountLine, AmountLeftBlankLine, TraceLine


@capability(identifier="amount_if_count")
class AmountIfCount(Capability):
    """Produces `output`: the consumed `amount` if the consumed `count` is not 0, else a blank."""

    CONSUMES: ClassVar[Mapping[str, type]] = {"amount": Decimal, "count": int}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": Decimal}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"amount", "count"})
    MAY_BE_BLANK: ClassVar[frozenset[str]] = frozenset({"output"})

    def __init__(self, amount: Money, count: ArtifactKind[int], output: Money) -> None:
        """Wire the capability: the amount it passes on, the count it reads, the kind produced."""
        super().__init__(amount=amount, count=count, output=output)
        self._amount = amount
        self._count = count
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        amount = self._input(inputs, self._amount).value
        count = self._input(inputs, self._count).value
        if count == 0:
            left_blank: tuple[TraceLine, ...] = (
                AmountLeftBlankLine(
                    output=self._output,
                    amount_kind=self._amount,
                    amount_value=amount,
                    count_kind=self._count,
                ),
            )
            return CapabilityResult(outputs=(Artifact(self._output, BLANK),), trace=left_blank)
        kept: tuple[TraceLine, ...] = (
            AmountIfCountLine(
                output=self._output,
                amount_kind=self._amount,
                amount_value=amount,
                count_kind=self._count,
                count=count,
            ),
        )
        return CapabilityResult(outputs=(Artifact(self._output, amount),), trace=kept)
