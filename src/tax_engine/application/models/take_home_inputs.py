"""The answer to a take-home inputs request: every input of the return, as its form declares it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.application.models.take_home import UnitDescription
from tax_engine.domain.take_home import AnswerType


@dataclass(frozen=True, slots=True)
class TakeHomeInput:
    """One input of a take-home return, as its form declares it.

    `name` is the kind's identifier. `kind` is what it takes (a whole number, an exact decimal,
    and so on). `title` and `reference` are the figure's printed title and line, `unit` its unit
    (`None` for none of each). `minimum` and `maximum` are a limit its form itself prints, resolved
    for the tax year, `None` for no limit on that end. `optional` is false for a required input.
    """

    name: str
    title: str | None
    reference: str | None
    kind: AnswerType
    unit: UnitDescription | None
    minimum: Decimal | None
    maximum: Decimal | None
    optional: bool


@dataclass(frozen=True, slots=True)
class TakeHomeInputsResult:
    """Every input the forms of the return declare, in declaration order."""

    inputs: tuple[TakeHomeInput, ...]
