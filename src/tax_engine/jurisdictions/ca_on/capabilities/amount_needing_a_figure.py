"""Amount needing a figure: a money artifact passed on unchanged, refused when it is above 0 and
neither of two figures it rests on was given.

Schedule ON(S2) line 5 reads their line 26000 and their Form ON428 line 8, and lines 10 and 11 turn
line 5 into the transfer of line 4. Both figures left out read as 0 on line 5, which makes the whole
of line 4 transferable, so an amount above 0 with both left out is refused, naming both and asking
for their taxable income (line 26000). An amount of 0 claims nothing, so it needs neither figure and
is passed on. A blank `amount` is refused.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, Money
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.jurisdictions.ca_on.trace import AmountNeedingAFigureLine


@capability(identifier="amount_needing_a_figure")
class AmountNeedingAFigure(Capability):
    """Produces `output`: the consumed `amount`, unchanged, unless it is above 0 and both `first`
    and `second` are blank."""

    CONSUMES: ClassVar[Mapping[str, type]] = {
        "amount": Decimal,
        "first": Decimal,
        "second": Decimal,
    }
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": Decimal}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"first", "second"})

    def __init__(self, amount: Money, first: Money, second: Money, output: Money) -> None:
        """Wire the capability: the kind passed on, the two figures it needs one of, the kind
        produced."""
        super().__init__(amount=amount, first=first, second=second, output=output)
        self._amount = amount
        self._first = first
        self._second = second
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        amount = self._input(inputs, self._amount).value
        given = tuple(
            kind for kind in (self._first, self._second) if not self._input(inputs, kind).is_blank
        )
        if amount > 0 and not given:
            raise BlankNotAllowedError(
                f"{type(self).__name__}: {self._first.label!r} and {self._second.label!r} were "
                f"both left blank, so {self._output.label!r} of {amount} cannot be claimed; give "
                "their taxable income (line 26000 of their return)"
            )
        return CapabilityResult(
            outputs=(Artifact(self._output, amount),),
            trace=(
                AmountNeedingAFigureLine(
                    output=self._output,
                    amount_kind=self._amount,
                    amount_value=amount,
                    given=given,
                ),
            ),
        )
