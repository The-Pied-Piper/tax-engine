"""ChildUnderAge: NU428 line 18, whether one child of the chart "Details of amount for young
children" counts, from the date of birth.

The guide (5014-PC, line 58230) pays $1,200 for each child if "The child was less than 6 years of
age at any time in 2025". The output is 1 when the child is under the `age` (the printed 6) on at
least one day of the tax year, that is when the child is born by 31 December and reaches the age
after 1 January, and 0 when not. A child born on 29 February reaches the age on 1 March in a common
year. The living-with-you and other claim conditions are the filer's answers.

The date is validated by the check it shares with `MonthsUnderAge` (`ChildBirthDate`), with the
same refusals. Records one `ChildUnderAgeLine`.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.capability import CapabilityResult, capability
from tax_engine.jurisdictions.ca.capabilities.child_birth_date import ChildBirthDate
from tax_engine.jurisdictions.ca.trace import ChildUnderAgeLine


@capability(identifier="child_under_age")
class ChildUnderAge(ChildBirthDate):
    """Produces `output`: 1 when the child of the consumed date of birth (`year`, `month`, `day`)
    is under the `age` at any time in the tax year, else 0.
    """

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        born = self._born(inputs)
        counts = self._reaches_age(born) > date(self._tax_year, 1, 1)
        result = Decimal(int(counts))
        return CapabilityResult(
            outputs=(Artifact(self._output, result),),
            trace=(
                ChildUnderAgeLine(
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
