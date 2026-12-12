"""ChildBirthDate: the date-of-birth reading shared by the capabilities that work a child's age
out from the chart "Details of amount for young children" (`ca/months_under_age` and
`ca/child_under_age`).

Both take the same parameters (the printed `age` and the `tax_year`, whole numbers) and the same
three consumed counts (the `year`, `month` and `day` of birth), and both refuse an impossible date
the same way before reading it. This base holds that, so the refusals are written once; a subclass
adds what it produces and its `compute`. It is not registered: only its subclasses carry an
identifier.
"""

from __future__ import annotations

import calendar
from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.capability import Capability
from tax_engine.domain.errors import InputAboveBoundError, InvalidCapabilityError, ValidationError
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.jurisdictions.ca.capabilities.months_from_birth_month import MONTHS_IN_A_YEAR


class ChildBirthDate(Capability):
    """Reads and validates the consumed date of birth (`year`, `month`, `day`) against the
    `tax_year`, and gives the day the child reaches the `age`.
    """

    PARAMETERS: ClassVar[Mapping[str, ParameterKind[Amount]]] = {"age": AMOUNT, "tax_year": AMOUNT}
    CONSUMES: ClassVar[Mapping[str, type]] = {"year": int, "month": int, "day": int}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": Decimal}

    def __init__(
        self,
        age: ParameterDataset[Amount],
        tax_year: ParameterDataset[Amount],
        year: ArtifactKind[int],
        month: ArtifactKind[int],
        day: ArtifactKind[int],
        output: ArtifactKind[Decimal],
    ) -> None:
        """Wire the capability: the age and tax year datasets, the three parts of the date of
        birth, and the kind produced.

        Raises InvalidCapabilityError when the age or the tax year is not a whole number.
        """
        super().__init__(year=year, month=month, day=day, output=output)
        self._age = self._whole(age)
        self._tax_year = self._whole(tax_year)
        self._year = year
        self._month = month
        self._day = day
        self._output = output

    def _whole(self, dataset: ParameterDataset[Amount]) -> int:
        figure = dataset.values.value
        if figure != figure.to_integral_value():
            raise InvalidCapabilityError(
                f"{type(self).__name__}: {dataset.family} is {figure}, not a whole number"
            )
        return int(figure)

    def _born(self, inputs: tuple[Artifact[Any], ...]) -> date:
        """The consumed date of birth.

        Raises ValidationError for a month outside 1 to 12 or a day the month does not have (29
        February in a common year included), and InputAboveBoundError for a year after the tax
        year, each naming the filer's input kind and value.
        """
        year = self._input(inputs, self._year).value
        month = self._input(inputs, self._month).value
        day = self._input(inputs, self._day).value
        if not 1 <= month <= MONTHS_IN_A_YEAR:
            raise ValidationError(
                f"{self._month.identifier} {month} is not a month from 1 to {MONTHS_IN_A_YEAR}"
            )
        if year < 1:
            raise ValidationError(f"{self._year.identifier} {year} is not a year from 1")
        if not 1 <= day <= calendar.monthrange(year, month)[1]:
            raise ValidationError(
                f"{self._day.identifier} {day} is not a day of month {month} of {year}"
            )
        if year > self._tax_year:
            raise InputAboveBoundError(
                f"{self._year.identifier} {year} is above the tax year {self._tax_year}"
            )
        return date(year, month, day)

    def _reaches_age(self, born: date) -> date:
        """The birthday on which the child reaches the age: 29 February falls on 1 March in a
        common year."""
        year = born.year + self._age
        if born.month == 2 and born.day == 29 and not calendar.isleap(year):
            return date(year, 3, 1)
        return date(year, born.month, born.day)
