"""ChildNotEligibleDependant: NS428 and NU428 line 18, whether one child of the chart "Details of
amount for young children" is not the dependant claimed on Schedule 5 line 30400.

The guides allow no young-children claim for a child claimed as an eligible dependant (5003-PC,
line 58230: "No one has claimed the amount for an eligible dependant on line 58160 for the child";
5014-PC, line 58230: "You cannot claim this amount if anyone made a claim for this child as an
eligible dependant on line 58160"). Schedule 5 (CRA 5000-S5-25E) line 30400, block "Information
about your dependant", asks the "Year of birth" of that dependant. The year cannot name the child,
so the output is 0 when the child's year of birth is the dependant's and the amount for an eligible
dependant is claimed on line 58160 (the provincial line 16, above 0), and 1 otherwise, also when
the dependant's year is blank (no dependant named) or nothing is claimed (a blank line 16).
When an earlier child of the chart has the dependant's year too, the year cannot say which of them
is the dependant, so a claim on line 58160 with such a year is refused. Records one
`ChildNotEligibleDependantLine`.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any, ClassVar

from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.blank import BLANK
from tax_engine.domain.capability import Capability, CapabilityResult, capability
from tax_engine.domain.errors import InvalidCapabilityError, ValidationError
from tax_engine.domain.kinds import RecordListKind
from tax_engine.domain.record_list import RecordList
from tax_engine.jurisdictions.ca.trace import ChildNotEligibleDependantLine


@capability(identifier="child_not_eligible_dependant")
class ChildNotEligibleDependant(Capability):
    """Produces `output`: 0 when the consumed `year` of birth is the consumed `dependant_year` and
    the consumed `claimed` amount is above 0, else 1. Raises ValidationError in the 0 case when the
    consumed `earlier_years`, the years of birth of the children of the earlier columns, hold the
    dependant's year as well.
    """

    CONSUMES: ClassVar[Mapping[str, type]] = {
        "year": int,
        "dependant_year": int,
        "claimed": Decimal,
        "earlier_years": RecordList,
    }
    PRODUCES: ClassVar[Mapping[str, type]] = {"output": int}
    BLANK_ALLOWED: ClassVar[frozenset[str]] = frozenset({"dependant_year", "claimed"})

    def __init__(
        self,
        year: ArtifactKind[int],
        dependant_year: ArtifactKind[int],
        claimed: ArtifactKind[Decimal],
        earlier_years: RecordListKind,
        output: ArtifactKind[int],
    ) -> None:
        """Wire the capability: the child's year of birth, the dependant's, the amount claimed on
        line 58160, the record list of the earlier columns' years of birth, the count produced.

        Raises InvalidCapabilityError when the list kind does not have exactly one field, a count.
        """
        super().__init__(
            year=year,
            dependant_year=dependant_year,
            claimed=claimed,
            earlier_years=earlier_years,
            output=output,
        )
        if not isinstance(earlier_years, RecordListKind):
            raise InvalidCapabilityError(
                f"{type(self).__name__}: CONSUMES slot 'earlier_years' must be a record-list kind"
            )
        count_fields = [kind for kind in earlier_years.fields if issubclass(kind.value_type, int)]
        if len(earlier_years.fields) != 1 or not count_fields:
            raise InvalidCapabilityError(
                f"{type(self).__name__}: CONSUMES slot 'earlier_years' must be a record list of "
                "exactly one count field"
            )
        self._earlier_years = earlier_years
        self._earlier_field = count_fields[0]
        self._year = year
        self._dependant_year = dependant_year
        self._claimed = claimed
        self._output = output

    def compute(self, inputs: tuple[Artifact[Any], ...]) -> CapabilityResult:
        year = self._input(inputs, self._year).value
        dependant = self._input(inputs, self._dependant_year)
        claimed = self._input(inputs, self._claimed)
        counted = (
            1
            if dependant.is_blank
            or dependant.value != year
            or claimed.is_blank
            or claimed.value <= 0
            else 0
        )
        if counted == 0:
            earlier = self._input(inputs, self._earlier_years).value.records
            if any(record[self._earlier_field] == year for record in earlier):
                raise ValidationError(
                    f"{self._dependant_year.identifier} {year} is the year of birth of more "
                    "than one child"
                )
        return CapabilityResult(
            outputs=(Artifact(self._output, counted),),
            trace=(
                ChildNotEligibleDependantLine(
                    output=self._output,
                    year_kind=self._year,
                    year=year,
                    dependant_year_kind=self._dependant_year,
                    dependant_year=BLANK if dependant.is_blank else dependant.value,
                    claimed_kind=self._claimed,
                    claimed=BLANK if claimed.is_blank else claimed.value,
                    counted=counted,
                ),
            ),
        )
