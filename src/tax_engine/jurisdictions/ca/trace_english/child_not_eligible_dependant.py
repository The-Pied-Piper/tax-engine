"""English text for the trace lines of the `child_not_eligible_dependant` module of
`tax_engine.jurisdictions.ca.trace`: one renderer class per line class, each registered with
`@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.domain.blank import Blank
from tax_engine.jurisdictions.ca.trace.child_not_eligible_dependant import (
    ChildNotEligibleDependantLine,
)


@english_renderer
class ChildNotEligibleDependantRenderer:
    """English text for ChildNotEligibleDependantLine: the child's year of birth against the
    dependant's, and whether the child counts.
    """

    line_class = ChildNotEligibleDependantLine

    def render(self, line: ChildNotEligibleDependantLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        if isinstance(line.dependant_year, Blank):
            verdict = "no dependant is named, so the child counts"
        elif line.counted == 1 and line.dependant_year == line.year:
            verdict = (
                f"the dependant's year of birth {line.dependant_year}, but no amount is claimed "
                "on line 58160, so the child counts"
            )
        elif line.counted == 1:
            verdict = (
                f"not the dependant's year of birth {line.dependant_year}, so the child counts"
            )
        else:
            verdict = (
                f"the dependant's year of birth {line.dependant_year}, so the child is claimed "
                "as the eligible dependant and does not count"
            )
        return f"Year of birth {line.year}: {verdict} ({line.counted})."
