"""English text for the trace lines of `tax_engine.jurisdictions.ca_mb.trace.subtract_counts`: one
renderer class per line class, each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.jurisdictions.ca_mb.trace.subtract_counts import SubtractedCountsLine


@english_renderer
class SubtractedCountsRenderer:
    """English text for SubtractedCountsLine."""

    line_class = SubtractedCountsLine

    def render(self, line: SubtractedCountsLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.minuend, line.minuend_count)} less "
            f"{names.figure(line.subtrahend, line.subtrahend_count)} gives "
            f"{names.shown(line.label, line.result)}"
        )
