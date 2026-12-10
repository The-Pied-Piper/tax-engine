"""MonthsFromBirthMonth: Schedule 8 Part 2 line A, the months of the year counted from the month of
birth, for the two conditions that turn on it.

"a) You turned 18 years of age in 2025. Enter the number of months in the year after the month you
turned 18 on line A" (`MonthsAfterBirthMonth`: 12 minus the month of birth, born in July 5, born in
December 0) and "f) You turned 70 years of age in 2025 and did not elect to stop paying CPP
contributions. Enter the number of months in the year, up to and including the month you turned 70
years of age, on line A" (`MonthsUpToBirthMonth`: the month of birth itself, born in July 7, born in
January 1). Each counts only when its flag says the filer turned that age in the year. The output is
12 when the flag is 0, the year of birth is blank or the month is blank. A month given with a blank
year of birth is refused, since the month answers nothing without the year. A month outside 1 to 12
is refused. When the flag is 1 and the month is given, typed months
other than 12 are refused. Each records one `MonthsFromBirthMonthLine`.
"""

from __future__ import annotations

from abc import abstractmethod
from collections.abc import Mapping
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.blank import BLANK, Blank
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import ValidationError
from tax_engine.jurisdictions.ca.catalog.deductions import CPP_MONTHS
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_MONTH
from tax_engine.jurisdictions.ca.trace import MonthsFromBirthMonthLine

MONTHS_IN_A_YEAR = 12


class MonthsFromBirthMonth(Capability):
    """Produces `output`: the months of the year counted from the consumed `month` of birth when
    the `flag` is 1, else 12.

    Undecorated: a subclass gives its `INCLUDES_BIRTH_MONTH` and `_months`, and carries the
    identifier. The `year` of birth is consumed only to refuse a `month` given without it. A blank
    `year` or `month` reaches `compute` under the `compute` rule.
    """

    INCLUDES_BIRTH_MONTH: ClassVar[bool]
    CONSUMES: ClassVar[Mapping[str, type]] = {"flag": int, "year": int, "month": int, "typed": int}
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": int}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"year", "month"})

    def __init__(
        self,
        flag: ArtifactKind[int],
        year: ArtifactKind[int],
        month: ArtifactKind[int],
        typed: ArtifactKind[int],
        output: ArtifactKind[int],
    ) -> None:
        """Wire the capability: the flag that the condition applies, the year and the month of
        birth, the typed months, and the kind produced.
        """
        super().__init__(flag=flag, year=year, month=month, typed=typed, output=output)
        self._flag = flag
        self._year = year
        self._month = month
        self._typed = typed
        self._output = output

    @abstractmethod
    def _months(self, month: int) -> int:
        """The months of the year the condition leaves for a month of birth from 1 to 12."""

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        flag = self._input(inputs, self._flag).value
        given = self._input(inputs, self._month)
        month = BLANK if given.is_blank else given.value
        if not isinstance(month, Blank) and self._input(inputs, self._year).is_blank:
            raise ValidationError(
                f"{BIRTH_MONTH.identifier} {month} was given without a year of birth: "
                f"the month answers nothing without the year"
            )
        if not isinstance(month, Blank) and not 1 <= month <= MONTHS_IN_A_YEAR:
            raise ValidationError(
                f"{BIRTH_MONTH.identifier} {month} is not a month from 1 to {MONTHS_IN_A_YEAR}"
            )
        typed = self._input(inputs, self._typed).value
        if flag == 1 and not isinstance(month, Blank) and typed != MONTHS_IN_A_YEAR:
            raise ValidationError(
                f"A filer who turns 18 or 70 this year cannot also give part-year CPP months: "
                f"the form counts the months where every condition holds together, and the "
                f"engine does not know which months the typed ones are "
                f"({CPP_MONTHS.identifier} {typed}, not {MONTHS_IN_A_YEAR})"
            )
        result = (
            self._months(month) if flag == 1 and not isinstance(month, Blank) else MONTHS_IN_A_YEAR
        )
        return CapabilityResult(
            outputs=(Artifact(self._output, result),),
            trace=(
                MonthsFromBirthMonthLine(
                    self._output,
                    self._flag,
                    flag,
                    self._month,
                    month,
                    self.INCLUDES_BIRTH_MONTH,
                    result,
                ),
            ),
        )


@capability(identifier="months_after_birth_month")
class MonthsAfterBirthMonth(MonthsFromBirthMonth):
    """Produces `output`: the months of the year after the `month` of birth when the `flag` is 1,
    else 12.
    """

    INCLUDES_BIRTH_MONTH = False

    def _months(self, month: int) -> int:
        return MONTHS_IN_A_YEAR - month


@capability(identifier="months_up_to_birth_month")
class MonthsUpToBirthMonth(MonthsFromBirthMonth):
    """Produces `output`: the months of the year up to and including the `month` of birth when the
    `flag` is 1, else 12.
    """

    INCLUDES_BIRTH_MONTH = True

    def _months(self, month: int) -> int:
        return month
