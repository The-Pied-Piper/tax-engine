"""The take-home inputs use case: the request, and the answer listing every input of the return.

The ranges and the optional flag are the domain's declarations (`tax_engine.domain.take_home`);
these are the use case's input and output, with the unit text a `TakeHomeText` port supplies.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from tax_engine.application.models.take_home import UnitDescription
from tax_engine.domain.jurisdiction_code import JurisdictionCode


class InputKind(Enum):
    """What an answer is: a whole number (`count`) or an exact decimal (`amount`)."""

    COUNT = "count"
    AMOUNT = "amount"


@dataclass(frozen=True, slots=True)
class TakeHomeInputsRequest:
    """The jurisdiction and tax year whose take-home inputs are asked for."""

    jurisdiction: JurisdictionCode
    tax_year: int


@dataclass(frozen=True, slots=True)
class TakeHomeInput:
    """One input of a take-home return, as its form declares it.

    `name` is what `TakeHomeRequest` takes (the salary is its own field). `title` and `reference`
    are the figure's printed title and line (`reference` is `None` for none); `unit` is `None` for
    a figure with none. `minimum` and `maximum` are the range resolved for the tax year, `None`
    for no limit on that end. `optional` is false only for the salary.
    """

    name: str
    title: str
    reference: str | None
    kind: InputKind
    unit: UnitDescription | None
    minimum: Decimal | None
    maximum: Decimal | None
    optional: bool


@dataclass(frozen=True, slots=True)
class TakeHomeInputsResult:
    """Every input of the take-home return: the salary first, then each optional answer in the
    order the jurisdiction declares them."""

    inputs: tuple[TakeHomeInput, ...]
