"""What a take-home answer holds, in the answer's language.

The figures and sums are the domain's (`tax_engine.domain.take_home`); these are the use case's
input and output, with the unit text and the trace sentences a `TakeHomeText` port supplies.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class UnitDescription:
    """How a figure is written with its unit, in the answer's language."""

    name: str
    placement: str
    singular: str
    plural: str
    spaced: bool
    as_percentage: bool


@dataclass(frozen=True, slots=True)
class Rate:
    """A rate as read, with the unit it is written in."""

    value: Decimal
    unit: UnitDescription


@dataclass(frozen=True, slots=True)
class DeductionFigure:
    """One named amount taken off the salary."""

    name: str
    amount: Decimal


@dataclass(frozen=True, slots=True)
class Benefit:
    """One money part paid to the person: the form's title and line, its amount and its unit."""

    title: str
    reference: str | None
    amount: Decimal
    unit: UnitDescription


@dataclass(frozen=True, slots=True)
class Saving:
    """One money part the person puts aside: the form's title and line, its amount and its unit."""

    title: str
    reference: str | None
    amount: Decimal
    unit: UnitDescription


@dataclass(frozen=True, slots=True)
class TraceEntry:
    """One line of a form's trace, as shown: the figure it is about, its amount and its sentence."""

    label: str | None
    name: str | None
    reference: str | None
    amount: Decimal | None
    text: str
    unit: UnitDescription | None


@dataclass(frozen=True, slots=True)
class FormTrace:
    """The trace of one form: its title and its lines, in order."""

    form: str
    name: str | None
    lines: tuple[TraceEntry, ...]


@dataclass(frozen=True, slots=True)
class TakeHomeResult:
    """The answer: figures exact, the salary written to the cent, the total and
    the take-home plain sums of the figures.

    `figures` holds the income tax then each deduction, as computed; `income_tax` is the first of
    them. `savings` is the jurisdiction's own list of money put aside, every declared part listed
    (zeros included), and `total_savings` their sum: the take-home is the salary less
    `total_deductions` and less `total_savings`, and the savings are not part of `total_deductions`.
    `return_benefits` and `other_benefits` are the jurisdiction's own lists, every declared
    part listed (zeros included) and none counted in the take-home; both are empty where the
    jurisdiction declares none. A rate is `None` where the jurisdiction declares none; `trace` is
    `None` unless it was asked for.
    """

    salary: Decimal
    figures: tuple[DeductionFigure, ...]
    total_deductions: Decimal
    income_tax: Decimal
    savings: tuple[Saving, ...]
    total_savings: Decimal
    take_home: Decimal
    unit: UnitDescription
    average_tax_rate: Rate | None
    marginal_tax_rate: Rate | None
    return_benefits: tuple[Benefit, ...]
    other_benefits: tuple[Benefit, ...]
    trace: tuple[FormTrace, ...] | None
