"""English text for the trace lines of
`tax_engine.jurisdictions.ca_mb.trace.figure_needed_for_amount`: one renderer class per line class,
each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.figures import EnglishFigures
from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.jurisdictions.ca_mb.trace.figure_needed_for_amount import FigureNeededForAmountLine


@english_renderer
class FigureNeededForAmountRenderer:
    """English text for FigureNeededForAmountLine."""

    line_class = FigureNeededForAmountLine

    def render(self, line: FigureNeededForAmountLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        figure = names.of(line.figure_kind)
        amount = names.figure(line.amount_kind, line.amount_value)
        result = EnglishFigures.money(line.figure_value)
        if line.given:
            return f"{figure} is given for {amount}, gives {result}"
        return f"{amount} claims nothing, so {figure} is not needed, gives {result}"
