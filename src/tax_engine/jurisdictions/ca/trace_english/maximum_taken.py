"""English text for the trace lines of `tax_engine.jurisdictions.ca.trace.maximum_taken`: one
renderer class per line class, each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.jurisdictions.ca.trace.maximum_taken import MaximumTakenLine


@english_renderer
class MaximumTakenRenderer:
    """English text for MaximumTakenLine."""

    line_class = MaximumTakenLine

    def render(self, line: MaximumTakenLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return f"left blank, taken as {names.shown(line.label, line.maximum_value)}"
