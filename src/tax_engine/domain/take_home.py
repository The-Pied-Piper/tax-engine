"""Take-home pay: where a jurisdiction's figures are read and the rules that combine them.

A jurisdiction's manifest declares where each take-home figure is read (`TakeHomeFigures`). What a
caller asks and is answered, and how the answer is worded, belong to the application layer; the
rules that make the answer right are here: a figure is a decimal read from one worksheet, the
figures taken off share one unit, and the total and the take-home are plain sums of them.
"""

from __future__ import annotations

import re
from calendar import isleap
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactRegistry
from tax_engine.domain.errors import InvalidManifestError
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.unit import Unit
from tax_engine.domain.worksheet import Worksheet

CENTS = Decimal("0.01")


@dataclass(frozen=True, slots=True)
class FigureValue:
    """A figure as read: its exact amount and its unit, `None` when the figure has none."""

    amount: Decimal
    unit: Unit | None


@dataclass(frozen=True, slots=True)
class BenefitValue:
    """A benefit as listed: the form's title and line for it, its exact amount and its unit."""

    title: str
    reference: str | None
    amount: Decimal
    unit: Unit


@dataclass(frozen=True, slots=True)
class FigureReference:
    """Where a figure is read: the form whose worksheet holds it and its kind, by identifier."""

    form: str
    kind: str

    def read(
        self, sheets: Mapping[str, Sequence[Worksheet]], kinds: ArtifactRegistry
    ) -> FigureValue:
        """The figure off the one worksheet of its form.

        Raises InvalidManifestError if the form does not have exactly one worksheet or the figure
        is not a decimal.
        """
        artifact = self._artifact(sheets, kinds)
        if not isinstance(artifact.value, Decimal):
            raise InvalidManifestError(f"take_home: {self.kind!r} is not a decimal")
        return FigureValue(artifact.value, artifact.unit)

    def _artifact(
        self, sheets: Mapping[str, Sequence[Worksheet]], kinds: ArtifactRegistry
    ) -> Artifact[Any]:
        found = sheets[self.form]
        if len(found) != 1:
            raise InvalidManifestError(
                f"take_home: form {self.form!r} has {len(found)} worksheets, not one"
            )
        return found[0].get(kinds.kind(self.kind))

    def read_benefit(
        self, sheets: Mapping[str, Sequence[Worksheet]], kinds: ArtifactRegistry
    ) -> BenefitValue:
        """The figure as a listed benefit: its title and line as its form prints them.

        A line left blank is listed as 0.00, since a benefit the person gets nothing of is still
        listed. Raises InvalidManifestError as `read` does, and if the form gives the figure no
        title or the figure has no unit.
        """
        artifact = self._artifact(sheets, kinds)
        if artifact.is_blank:
            value = FigureValue(CENTS * 0, artifact.unit)
        else:
            value = self.read(sheets, kinds)
        sheet = sheets[self.form][0]
        label = kinds.kind(self.kind).label
        title = sheet.title(label)
        if title is None:
            raise InvalidManifestError(f"take_home: {self.kind!r} has no title in {self.form!r}")
        if value.unit is None:
            raise InvalidManifestError(f"take_home: {self.kind!r} has no unit")
        return BenefitValue(title, sheet.reference(label), value.amount, value.unit)


@dataclass(frozen=True, slots=True)
class Bound:
    """One end of an input's range: a decimal, or a named value resolved for the tax year.

    The named values are `tax_year` and `days_in_tax_year` (365, or 366 in a leap year).
    """

    value: Decimal | None
    name: str | None

    TAX_YEAR: ClassVar[str] = "tax_year"
    DAYS_IN_TAX_YEAR: ClassVar[str] = "days_in_tax_year"

    @classmethod
    def of(cls, text: str) -> Bound:
        """The bound written as `text`: a decimal, or one of the two named values.

        Raises InvalidManifestError for anything else.
        """
        if text in (cls.TAX_YEAR, cls.DAYS_IN_TAX_YEAR):
            return cls(None, text)
        number = Decimal(text) if re.fullmatch(r"[0-9]+(\.[0-9]+)?", text) else None
        if number is None:
            raise InvalidManifestError(
                f"take_home: bound {text!r} is neither a decimal nor {cls.TAX_YEAR} "
                f"or {cls.DAYS_IN_TAX_YEAR}"
            )
        return cls(number, None)

    def at(self, tax_year: int) -> Decimal:
        """The number this bound is in `tax_year`."""
        if self.value is not None:
            return self.value
        if self.name == self.TAX_YEAR:
            return Decimal(tax_year)
        return Decimal(366 if isleap(tax_year) else 365)


@dataclass(frozen=True, slots=True)
class InputValue:
    """An input as listed: what its form declares of it, with its range resolved for a tax year."""

    name: str
    title: str
    reference: str | None
    is_count: bool
    unit: Unit | None
    minimum: Decimal | None
    maximum: Decimal | None
    optional: bool


@dataclass(frozen=True, slots=True)
class TakeHomeInputReference:
    """An optional answer the take-home takes: the input's kind, by identifier, and its range.

    The title, line, unit and optional flag are the input's own declaration in the manifest's
    forms. A bound left out (`None`) is no limit on that end.
    """

    kind: str
    minimum: Bound | None
    maximum: Bound | None

    def read(
        self,
        kinds: ArtifactRegistry,
        *,
        title: str | None,
        reference: str | None,
        required: bool,
        unit: Unit | None,
        tax_year: int,
    ) -> InputValue:
        """The input as listed, from its declaration (`title`, `reference`, `required`, `unit`).

        Raises InvalidManifestError if the form gives the input no title.
        """
        if not title:
            raise InvalidManifestError(f"take_home: input {self.kind!r} has no title")
        return InputValue(
            name=self.kind,
            title=title,
            reference=reference,
            is_count=isinstance(kinds.kind(self.kind), CountKind),
            unit=unit,
            minimum=None if self.minimum is None else self.minimum.at(tax_year),
            maximum=None if self.maximum is None else self.maximum.at(tax_year),
            optional=not required,
        )


@dataclass(frozen=True, slots=True)
class TakeHomeFigures:
    """The figures a jurisdiction's take-home answer is made of, by identifier.

    `salary` is the kind of the one input the caller gives. `income_tax` is the figure of that
    name; `deductions` are the other figures taken off the salary, each under the name its answer
    carries. The total taken off the salary is `income_tax` plus every one of them. The marginal
    rates are declared only where the jurisdiction's return computes them.

    `return_benefits` and `other_benefits` are the jurisdiction's own lists of money paid to the
    person (parts of the return's refundable credits, and benefits paid outside the return), each
    entry listed with its title and line. Nothing in them is taken off the salary or counts toward
    the take-home.

    `inputs` are the optional answers the jurisdiction takes beside the salary, in the order they
    are listed, each an input of one of the manifest's forms named once.
    """

    salary: str
    income_tax: FigureReference
    deductions: tuple[tuple[str, FigureReference], ...]
    average_tax_rate: FigureReference | None = None
    marginal_tax_rate: FigureReference | None = None
    return_benefits: tuple[FigureReference, ...] = ()
    other_benefits: tuple[FigureReference, ...] = ()
    inputs: tuple[TakeHomeInputReference, ...] = ()

    INCOME_TAX = "income_tax"

    def __post_init__(self) -> None:
        object.__setattr__(self, "deductions", tuple(self.deductions))
        object.__setattr__(self, "return_benefits", tuple(self.return_benefits))
        object.__setattr__(self, "other_benefits", tuple(self.other_benefits))
        object.__setattr__(self, "inputs", tuple(self.inputs))
        kinds = [entry.kind for entry in self.inputs]
        for kind in kinds:
            if kinds.count(kind) > 1:
                raise InvalidManifestError(f"take_home: input {kind!r} is named twice")
        names = [name for name, _ in self.deductions]
        for name in names:
            if names.count(name) > 1 or name == self.INCOME_TAX:
                raise InvalidManifestError(f"take_home: deduction {name!r} is named twice")

    @property
    def figures(self) -> tuple[tuple[str, FigureReference], ...]:
        """Each figure of the total with its name: the income tax, then the deductions."""
        return ((self.INCOME_TAX, self.income_tax), *self.deductions)

    @property
    def references(self) -> tuple[FigureReference, ...]:
        """Every figure that is read, the rates and the benefits included."""
        rates = (self.average_tax_rate, self.marginal_tax_rate)
        return (
            *(reference for _, reference in self.figures),
            *(rate for rate in rates if rate is not None),
            *self.return_benefits,
            *self.other_benefits,
        )


def shared_unit(who: str, values: Iterable[FigureValue]) -> Unit:
    """The one unit every figure in `values` is in; `who` names the answer in the error.

    Raises InvalidManifestError if they are in different units or any has none.
    """
    units = {value.unit for value in values}
    if len(units) != 1 or None in units:
        raise InvalidManifestError(f"{who}: the figures do not share one unit")
    (unit,) = units
    assert unit is not None  # `None in units` was refused above
    return unit


def rate_unit(who: str, value: FigureValue) -> Unit:
    """The unit of a rate; a rate without one is refused as InvalidManifestError."""
    if value.unit is None:
        raise InvalidManifestError(f"{who}: the rate has no unit")
    return value.unit


@dataclass(frozen=True, slots=True)
class Totals:
    """The salary less the figures taken off it: plain sums of printed cent lines.

    The salary is written to the cent (a salary is refused below a cent, so nothing is rounded).
    """

    salary: Decimal
    income_tax: Decimal
    total_deductions: Decimal
    take_home: Decimal

    @classmethod
    def of(cls, salary: Decimal, figures: Iterable[tuple[str, Decimal]]) -> Totals:
        """Take-home is the salary less the sum of the figures; only the salary is set to cents."""
        kept = tuple(figures)
        total = sum((amount for _, amount in kept), Decimal(0))
        income_tax = sum(
            (amount for name, amount in kept if name == TakeHomeFigures.INCOME_TAX), Decimal(0)
        )
        return cls(
            salary=salary.quantize(CENTS),
            income_tax=income_tax,
            total_deductions=total,
            take_home=salary - total,
        )
