"""English text for the trace lines of `tax_engine.jurisdictions.ca.trace.months_from_birth_month`:
one renderer class per line class, each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.domain.blank import Blank
from tax_engine.jurisdictions.ca.trace.months_from_birth_month import MonthsFromBirthMonthLine


@english_renderer
class MonthsFromBirthMonthRenderer:
    """English text for MonthsFromBirthMonthLine: 12 when the flag is 0 or the month is blank,
    else the month and the months it leaves, after it or up to and including it.
    """

    line_class = MonthsFromBirthMonthLine

    def render(self, line: MonthsFromBirthMonthLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        flag = names.figure(line.flag_kind, line.flag)
        if line.flag == 0:
            return f"{line.result}, because {flag} does not apply"
        if isinstance(line.month, Blank):
            return f"{line.result}, because {names.of(line.month_kind)} is blank"
        noun = "month" if line.result == 1 else "months"
        ending = "up to and including it" if line.includes_birth_month else "after it"
        return (
            f"{names.figure(line.month_kind, line.month)}, because {flag} applies, "
            f"leaves {line.result} {noun} {ending}"
        )
