"""English text for the trace lines of `tax_engine.jurisdictions.ca.trace.child_under_age`: one
renderer class per line class, each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.jurisdictions.ca.trace.child_under_age import ChildUnderAgeLine


@english_renderer
class ChildUnderAgeRenderer:
    """English text for ChildUnderAgeLine: the date of birth and whether the child is under the age
    at some time in the year.
    """

    line_class = ChildUnderAgeLine

    def render(self, line: ChildUnderAgeLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        born = f"{line.year:04d}-{line.month:02d}-{line.day:02d}"
        count = f"{line.counted:f}"
        if line.counted == 1:
            verdict = (
                f"under {line.age} years of age at some time in {line.tax_year}, "
                "so the child counts"
            )
        else:
            verdict = (
                f"not under {line.age} years of age at any time in {line.tax_year}, "
                "so the child does not count"
            )
        return f"Date of birth {born}: {verdict} ({count})."
