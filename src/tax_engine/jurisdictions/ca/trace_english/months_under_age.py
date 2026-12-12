"""English text for the trace lines of `tax_engine.jurisdictions.ca.trace.months_under_age`: one
renderer class per line class, each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.jurisdictions.ca.trace.months_under_age import MonthsUnderAgeLine


@english_renderer
class MonthsUnderAgeRenderer:
    """English text for MonthsUnderAgeLine: the date of birth and the months of the year that start
    on or after it while the child is under the age.
    """

    line_class = MonthsUnderAgeLine

    def render(self, line: MonthsUnderAgeLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        born = f"{line.year:04d}-{line.month:02d}-{line.day:02d}"
        count = f"{line.months:f}"
        noun, verb = ("month", "starts") if line.months == 1 else ("months", "start")
        return (
            f"Date of birth {born}: {count} {noun} of {line.tax_year} {verb} on or after it "
            f"while the child is under {line.age} years of age."
        )
