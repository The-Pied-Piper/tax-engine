"""MonthsUnderAge: NS428 and PE428 line 18, the "Number of eligible months" of the chart "Details of
amount for young children" for one child, from the date of birth.

The guide (5003-PC, line 58230) pays $100 per month for a child who "was less than 6 years of age
and living with you on the first day of the month". The output counts the months of the tax year
whose first day is on or after the date of birth and on which the child has not reached the `age`
(the printed 6): the child reaches it on the birthday, and a child born on 29 February reaches it on
1 March in a common year. The living-with-you and other claim conditions are the filer's answers.

The date is validated before any month is counted, each refusal a `ValidationError` naming the
filer's input kind and value: a month outside 1 to 12, a day the month does not have (29 February
in a common year included), and a year after the tax year (`InputAboveBoundError`). Records one
`MonthsUnderAgeLine`.
"""

from __future__ import annotations

import calendar
from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import InputAboveBoundError, InvalidCapabilityError, ValidationError
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.jurisdictions.ca.trace import MonthsUnderAgeLine

MONTHS_IN_A_YEAR = 12


@capability(identifier="months_under_age")
class MonthsUnderAge(Capability):
    """Produces `output`: the months of the tax year that start on or after the consumed date of
    birth (`year`, `month`, `day`) while the child is under the `age`.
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

    @staticmethod
    def _whole(dataset: ParameterDataset[Amount]) -> int:
        figure = dataset.values.value
        if figure != figure.to_integral_value():
            raise InvalidCapabilityError(
                f"MonthsUnderAge: {dataset.family} is {figure}, not a whole number"
            )
        return int(figure)

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        year = self._input(inputs, self._year).value
        month = self._input(inputs, self._month).value
        day = self._input(inputs, self._day).value
        if not 1 <= month <= MONTHS_IN_A_YEAR:
            raise ValidationError(
                f"{self._month.identifier} {month} is not a month from 1 to {MONTHS_IN_A_YEAR}"
            )
        if year < 1 or not 1 <= day <= calendar.monthrange(year, month)[1]:
            raise ValidationError(
                f"{self._day.identifier} {day} is not a day of month {month} of {year}"
            )
        if year > self._tax_year:
            raise InputAboveBoundError(
                f"{self._year.identifier} {year} is above the tax year {self._tax_year}"
            )
        born = date(year, month, day)
        reaches = self._birthday(year + self._age, month, day)
        months = sum(
            1
            for first in range(1, MONTHS_IN_A_YEAR + 1)
            if born <= date(self._tax_year, first, 1) < reaches
        )
        result = Decimal(months)
        return CapabilityResult(
            outputs=(Artifact(self._output, result),),
            trace=(
                MonthsUnderAgeLine(
                    self._output,
                    self._year,
                    year,
                    self._month,
                    month,
                    self._day,
                    day,
                    self._age,
                    self._tax_year,
                    result,
                ),
            ),
        )

    @staticmethod
    def _birthday(year: int, month: int, day: int) -> date:
        """The birthday in `year`: 29 February falls on 1 March in a common year."""
        if month == 2 and day == 29 and not calendar.isleap(year):
            return date(year, 3, 1)
        return date(year, month, day)
