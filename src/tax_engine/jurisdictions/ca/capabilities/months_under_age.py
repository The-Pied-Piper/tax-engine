"""MonthsUnderAge: NS428 and PE428 line 18, the "Number of eligible months" of the chart "Details of
amount for young children" for one child, from the date of birth.

The guide (5003-PC, line 58230) pays $100 per month for a child who "was less than 6 years of age
and living with you on the first day of the month". The output counts the months of the tax year
whose first day is on or after the date of birth and on which the child has not reached the `age`
(the printed 6): the child reaches it on the birthday, and a child born on 29 February reaches it on
1 March in a common year. The living-with-you and other claim conditions are the filer's answers.

The date is validated before any month is counted, by the check it shares with `ChildUnderAge`
(`ChildBirthDate`), each refusal a `ValidationError` naming the filer's input kind and value: a
month outside 1 to 12, a day the month does not have (29 February in a common year included), and a
year after the tax year (`InputAboveBoundError`). Records one `MonthsUnderAgeLine`.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.capability import CapabilityResult, capability
from tax_engine.jurisdictions.ca.capabilities.child_birth_date import ChildBirthDate
from tax_engine.jurisdictions.ca.capabilities.months_from_birth_month import MONTHS_IN_A_YEAR
from tax_engine.jurisdictions.ca.trace import MonthsUnderAgeLine


@capability(identifier="months_under_age")
class MonthsUnderAge(ChildBirthDate):
    """Produces `output`: the months of the tax year that start on or after the consumed date of
    birth (`year`, `month`, `day`) while the child is under the `age`.
    """

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        born = self._born(inputs)
        reaches = self._reaches_age(born)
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
                    born.year,
                    self._month,
                    born.month,
                    self._day,
                    born.day,
                    self._age,
                    self._tax_year,
                    result,
                ),
            ),
        )
